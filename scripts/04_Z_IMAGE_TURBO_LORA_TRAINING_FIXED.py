# ============================================================================
# LUNA VEGA - Z-IMAGE-TURBO LoRA TRAINING (FIXED VERSION)
# Fixed: Use correct parameter names for single-stream DiT architecture
# ============================================================================

print("=" * 80)
print("🧬 LUNA VEGA - Z-IMAGE-TURBO LoRA TRAINING (FIXED)")
print("=" * 80)

import os, shutil, sys, torch, time, gc
from PIL import Image
from diffusers import ZImagePipeline
from diffusers.optimization import get_scheduler
from peft import LoraConfig, get_peft_model_state_dict
from accelerate import Accelerator
from safetensors.torch import save_file
import torch.nn.functional as F

HF_TOKEN = os.environ.get("HF_TOKEN", "")
os.environ['HF_TOKEN'] = HF_TOKEN

# ============================================================================
# CELL 1: VERIFY
# ============================================================================
print("\n📦 CELL 1: VERIFYING")
if not torch.cuda.is_available():
    print("❌ No GPU!")
    exit(1)
print(f"✅ GPU: {torch.cuda.get_device_name(0)} ({torch.cuda.get_device_properties(0).total_memory/1e9:.1f} GB)")
print("✅ CELL 1 COMPLETE")

# ============================================================================
# CELL 2: PREPARE DATA
# ============================================================================
print("\n📁 CELL 2: PREPARING DATA")

IMG_DIR = "/kaggle/working/luna_z_final_training/images"
OUT_DIR = "/kaggle/working/luna_z_final_training/output"
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

TRAIN_INPUT = "/kaggle/input/datasets/lunavega/lvtrainingdata-zip"
print(f"Looking in: {TRAIN_INPUT}")

if not os.path.exists(TRAIN_INPUT):
    print(f"❌ Not found: {TRAIN_INPUT}")
    print(f"Contents of /kaggle/input/:")
    if os.path.exists("/kaggle/input"):
        for item in os.listdir("/kaggle/input"):
            print(f"  - {item}")
    exit(1)

# Find PNG files
png_files = [f for f in os.listdir(TRAIN_INPUT) if f.endswith('.png')]
if not png_files:
    # Search subdirectories
    for root, dirs, files in os.walk(TRAIN_INPUT):
        png_files = [f for f in files if f.endswith('.png')]
        if png_files:
            TRAIN_INPUT = root
            break

print(f"✅ Found {len(png_files)} images in: {TRAIN_INPUT}")

# Copy images and load
images = []
captions = []
for filename in sorted(png_files):
    shutil.copy2(os.path.join(TRAIN_INPUT, filename), os.path.join(IMG_DIR, filename))
    images.append(Image.open(os.path.join(TRAIN_INPUT, filename)).convert('RGB'))
    
    caption_path = os.path.join(TRAIN_INPUT, filename.replace('.png', '.txt'))
    if os.path.exists(caption_path):
        captions.append(open(caption_path).read().strip())
    else:
        captions.append("luna_vega, beautiful woman, portrait")

print(f"✅ Loaded {len(images)} images with captions")
print("✅ CELL 2 COMPLETE")

# ============================================================================
# CELL 3: TRAIN
# ============================================================================
print("\n🚀 CELL 3: TRAINING")

CONFIG = {
    "pretrained_model": "Tongyi-MAI/Z-Image-Turbo",
    "resolution": 1024,
    "epochs": 150,
    "lr": 1e-4,
    "lora_rank": 64,
    "lora_alpha": 32,
}

print(f"Model: {CONFIG['pretrained_model']}")
print(f"Images: {len(images)}")
print(f"Resolution: {CONFIG['resolution']}")
print(f"Epochs: {CONFIG['epochs']}")

# Load model (NO low_cpu_mem_usage to avoid meta tensors)
print("\n📦 Loading model...")
pipe = ZImagePipeline.from_pretrained(
    CONFIG["pretrained_model"],
    torch_dtype=torch.bfloat16,
    token=HF_TOKEN,
)
print("✅ Model loaded")

# Cache prompt embeddings using the pipeline's encode_prompt
# Z-Image uses single-stream DiT, so we need to get the combined embeddings
print("\n📝 Caching prompt embeddings...")
print("   Moving text encoder to CUDA...")
pipe.text_encoder = pipe.text_encoder.to("cuda")
print("   ✅ Text encoder on CUDA")

cached_embeds = []
for i, cap in enumerate(captions):
    with torch.no_grad():
        # ZImagePipeline.encode_prompt returns (prompt_embeds, pooled_prompt_embeds)
        # for the single-stream architecture
        prompt_embeds, pooled_prompt_embeds = pipe.encode_prompt(
            prompt=cap,
            device="cuda",
            num_images_per_prompt=1,
            do_classifier_free_guidance=False,
        )
        cached_embeds.append((prompt_embeds.cpu(), pooled_prompt_embeds.cpu()))
    if (i+1) % 10 == 0:
        print(f"   {i+1}/{len(captions)}...")
print(f"✅ Cached {len(cached_embeds)} embeddings")

if len(cached_embeds) == 0:
    print("❌ No embeddings cached! Check captions list.")
    exit(1)

# Move text encoder back to CPU before enabling offload
print("   Moving text encoder back to CPU...")
pipe.text_encoder = pipe.text_encoder.to("cpu")
torch.cuda.empty_cache()
print("   ✅ Text encoder on CPU")

# Setup LoRA on the transformer
print("\n🔧 Setting up LoRA...")
lora_config = LoraConfig(
    r=CONFIG["lora_rank"],
    lora_alpha=CONFIG["lora_alpha"],
    target_modules=["to_q", "to_k", "to_v", "to_out.0"],
)
pipe.transformer.add_adapter(lora_config)
pipe.transformer.train()
print("✅ LoRA setup complete")

# Enable offload AFTER caching
print("\n⚙️  Enabling offload...")
pipe.enable_sequential_cpu_offload(gpu_id=0)
print("✅ Offload enabled")

# Optimizer
params = [p for p in pipe.transformer.parameters() if p.requires_grad]
print(f"   Trainable params: {len(params)}")
optimizer = torch.optim.AdamW(params, lr=CONFIG["lr"])
scheduler = get_scheduler("cosine_with_restarts", optimizer, num_warmup_steps=20, num_training_steps=len(images)*CONFIG["epochs"])

# Training loop
print(f"\n🚀 STARTING TRAINING ({len(images)} images, {CONFIG['epochs']} epochs)...")
start = time.time()

for epoch in range(CONFIG["epochs"]):
    pipe.transformer.train()
    epoch_loss = 0.0
    batches = 0
    
    for idx in range(len(images)):
        try:
            # Use cached embeddings
            prompt_embeds, pooled_prompt_embeds = cached_embeds[idx]
            prompt_embeds = prompt_embeds.to(dtype=torch.bfloat16, device="cuda")
            pooled_prompt_embeds = pooled_prompt_embeds.to(dtype=torch.bfloat16, device="cuda")
            
            # Preprocess image
            img = images[idx]
            latents = pipe.image_processor.preprocess(img, CONFIG["resolution"], CONFIG["resolution"])
            latents = latents.to(dtype=torch.bfloat16, device="cuda")
            
            # Sample noise and timesteps
            noise = torch.randn_like(latents)
            timesteps = torch.randint(0, pipe.scheduler.config.num_train_timesteps, (1,), device="cuda").long()
            
            # Forward pass - Z-Image transformer expects:
            # - hidden_states (latents)
            # - timestep
            # - prompt_embeds (NOT encoder_hidden_states)
            # - pooled_prompt_embeds (NOT pooled_projections)
            # Check the actual signature by inspecting the model
            model_input = pipe.scheduler.scale_model_input(latents, timesteps) if hasattr(pipe.scheduler, 'scale_model_input') else latents
            
            # Get the transformer signature
            import inspect
            sig = inspect.signature(pipe.transformer.forward)
            params_names = list(sig.parameters.keys())
            print(f"   Transformer params: {params_names[:10]}...") if epoch == 0 and idx == 0 else None
            
            # Try the correct parameter names for Z-Image
            try:
                noise_pred = pipe.transformer(
                    hidden_states=model_input,
                    timestep=timesteps,
                    prompt_embeds=prompt_embeds,
                    pooled_prompt_embeds=pooled_prompt_embeds,
                    return_dict=False,
                )[0]
            except TypeError as e:
                # If that fails, try alternative parameter names
                if "unexpected keyword" in str(e):
                    print(f"   ⚠️  Retrying with alternative params...")
                    noise_pred = pipe.transformer(
                        model_input,
                        timesteps,
                        encoder_hidden_states=prompt_embeds,
                        pooled_projections=pooled_prompt_embeds,
                        return_dict=False,
                    )[0]
                else:
                    raise
            
            # Compute loss
            loss = F.mse_loss(noise_pred.float(), noise.float())
            
            # Backward pass
            loss.backward()
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()
            
            epoch_loss += loss.item()
            batches += 1
            
            # Clear memory
            del latents, noise, noise_pred, prompt_embeds, pooled_prompt_embeds
            torch.cuda.empty_cache()
            
        except Exception as e:
            print(f"⚠️  Error at idx {idx}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # End of epoch
    avg_loss = epoch_loss / max(batches, 1)
    elapsed = (time.time() - start) / 60
    eta = (CONFIG["epochs"] - epoch - 1) * (elapsed / max(epoch + 1, 1))
    
    print(f"✅ Epoch {epoch+1:3d}/{CONFIG['epochs']} | Loss: {avg_loss:.4f} | {elapsed:.1f}m | ETA: {eta:.0f}m")
    
    # Save checkpoint
    if (epoch+1) % 50 == 0:
        path = f"{OUT_DIR}/luna_vega_epoch{epoch+1}.safetensors"
        state_dict = get_peft_model_state_dict(pipe.transformer)
        save_file(state_dict, path)
        print(f"   💾 Saved: {path} ({os.path.getsize(path)/1e6:.1f} MB)")

# Final save
print("\n🎉 TRAINING COMPLETE!")
final = f"{OUT_DIR}/luna_vega_final.safetensors"
state_dict = get_peft_model_state_dict(pipe.transformer)
save_file(state_dict, final)
print(f"💾 Saved: {final} ({os.path.getsize(final)/1e6:.1f} MB)")
print(f"⏱️  Total time: {(time.time() - start) / 3600:.1f} hours")
