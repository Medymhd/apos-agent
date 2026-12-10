# ============================================================================
# LUNA VEGA - Z-IMAGE-TURBO LoRA TRAINING (V2 - NO OFFLOAD CONFLICTS)
# ============================================================================
# CHANGELOG:
# [2026-03-01 23:08] Fixed dataset path: /kaggle/input/datasets/lunavega/lvtrainingdata-zip
# [2026-03-01 23:08] Updated for Kaggle P100 GPU (A100 not available)
# [2026-03-01 21:45] Updated for Kaggle A100 40GB (your 16GB GPU won't fit Z-Image)
# [2026-03-01 20:05] Reduced target modules: 4 → 2 (to_q, to_v only)
# [2026-03-01 19:31] Reduced LoRA rank: 64 → 16 (memory optimization for 16GB GPU)
# [2026-03-01 18:28] Reverted offload: disk_offload doesn't exist → CPU offload + gradient checkpointing
# [2026-03-01 15:35] Changed offload: CPU → DISK offload (better for 16GB GPU + 50GB disk)
# [2026-03-01 15:32] Reverted resolution: 768 → 1024 (user request)
# [2026-03-01 15:32] Added changelog header for tracking changes
# [2026-03-01 08:44] Changed offload: CPU offload enabled
# [2026-03-01 08:30] Fixed tensor shape: Added frame dimension (B,C,F,H,W)
# [2026-03-01 08:16] Fixed encode_prompt: Removed invalid arguments
# [2026-03-01 08:00] Created V2: Removed sequential offload conflicts
# ============================================================================

print("=" * 80)
print("🧬 LUNA VEGA - Z-IMAGE-TURBO LoRA TRAINING V2 (KAGGLE)")
print("=" * 80)
print("📋 Kaggle GPU: P100 16GB (or T4 x2)")
print("   Your local 16GB GPU cannot fit Z-Image-Turbo training")
print("=" * 80)

import os, shutil, sys, torch, time, gc

# Memory optimization: prevent CUDA fragmentation
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'
from PIL import Image
from diffusers import ZImagePipeline
from diffusers.optimization import get_scheduler
from peft import LoraConfig, get_peft_model_state_dict
from safetensors.torch import save_file
import torch.nn.functional as F

HF_TOKEN = os.environ.get("HF_TOKEN", "")
os.environ['HF_TOKEN'] = HF_TOKEN

# ============================================================================
# CONFIG
# ============================================================================
CONFIG = {
    "pretrained_model": "Tongyi-MAI/Z-Image-Turbo",
    "resolution": 1024,  # Full resolution (reverted from 768)
    "epochs": 150,
    "lr": 1e-4,
    "lora_rank": 16,  # Reduced from 64 for 16GB GPU memory
    "lora_alpha": 8,  # Reduced proportionally (alpha = rank/2)
}

# Kaggle paths
IMG_DIR = "/kaggle/working/luna_z_training/images"
OUT_DIR = "/kaggle/working/luna_z_training/output"
TRAIN_INPUT = "/kaggle/input/datasets/lunavega/lvtrainingdata-zip"  # Your dataset path

os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

# ============================================================================
# LOAD DATA
# ============================================================================
print("\n📁 Loading data...")

png_files = [f for f in os.listdir(TRAIN_INPUT) if f.endswith('.png')]
if not png_files:
    for root, dirs, files in os.walk(TRAIN_INPUT):
        png_files = [f for f in files if f.endswith('.png')]
        if png_files:
            TRAIN_INPUT = root
            break

print(f"✅ Found {len(png_files)} images")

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

# ============================================================================
# LOAD MODEL
# ============================================================================
print("\n📦 Loading model...")
pipe = ZImagePipeline.from_pretrained(
    CONFIG["pretrained_model"],
    torch_dtype=torch.bfloat16,
    token=HF_TOKEN,
)
# Use model CPU offload + gradient checkpointing for memory efficiency
pipe.enable_model_cpu_offload()
print(f"✅ Model loaded with CPU offload")

# ============================================================================
# CACHE EMBEDDINGS
# ============================================================================
print("\n📝 Caching embeddings...")
cached = []
for i, cap in enumerate(captions):
    with torch.no_grad():
        # ZImagePipeline.encode_prompt has simpler signature
        result = pipe.encode_prompt(cap)
        # Handle return type - could be tuple or single tensor
        if isinstance(result, (tuple, list)):
            prompt_embeds = result[0]
            pooled_prompt_embeds = result[1] if len(result) > 1 else None
        else:
            prompt_embeds = result
            pooled_prompt_embeds = None
        cached.append((prompt_embeds, pooled_prompt_embeds))
    if (i+1) % 10 == 0:
        print(f"   {i+1}/{len(captions)}...")
print(f"✅ Cached {len(cached)} embeddings")

# ============================================================================
# SETUP LORA
# ============================================================================
print("\n🔧 Setting up LoRA...")
# Only train attention projections (fewer modules = less memory)
lora_config = LoraConfig(
    r=CONFIG["lora_rank"],
    lora_alpha=CONFIG["lora_alpha"],
    target_modules=["to_q", "to_v"],  # Reduced from 4 modules to 2
)
pipe.transformer.add_adapter(lora_config)
pipe.transformer.train()
# Enable gradient checkpointing to reduce memory usage
pipe.transformer.enable_gradient_checkpointing()
print("✅ LoRA setup complete + gradient checkpointing enabled")

# ============================================================================
# OPTIMIZER
# ============================================================================
params = [p for p in pipe.transformer.parameters() if p.requires_grad]
print(f"   Trainable params: {len(params)}")

# Try 8-bit Adam for memory savings (if bitsandbytes available)
try:
    import bitsandbytes as bnb
    optimizer = bnb.optim.AdamW8bit(params, lr=CONFIG["lr"])
    print("   ✅ Using 8-bit Adam (bitsandbytes)")
except ImportError:
    optimizer = torch.optim.AdamW(params, lr=CONFIG["lr"])
    print("   ⚠️  Using standard AdamW (bitsandbytes not available)")
scheduler = get_scheduler("cosine_with_restarts", optimizer, num_warmup_steps=20, num_training_steps=len(images)*CONFIG["epochs"])

# ============================================================================
# TRAINING LOOP
# ============================================================================
print(f"\n🚀 STARTING TRAINING ({len(images)} images, {CONFIG['epochs']} epochs)...")
start = time.time()

for epoch in range(CONFIG["epochs"]):
    pipe.transformer.train()
    epoch_loss = 0.0
    batches = 0
    
    for idx in range(len(images)):
        try:
            # Get cached embeddings - add batch dim
            prompt_embeds, _ = cached[idx]
            # Z-Image may return embeddings already on CPU, ensure correct dtype/device
            if isinstance(prompt_embeds, (list, tuple)):
                prompt_embeds = prompt_embeds[0]
            prompt_embeds = prompt_embeds.to(dtype=torch.bfloat16, device="cuda")
            # Add batch dimension if missing
            if prompt_embeds.ndim == 2:
                prompt_embeds = prompt_embeds.unsqueeze(0)  # [1, seq, dim]
            
            # Preprocess image
            img = images[idx]
            pixel_values = pipe.image_processor.preprocess(img, CONFIG["resolution"], CONFIG["resolution"])
            pixel_values = pixel_values.to(dtype=torch.bfloat16, device="cuda")
            
            # Encode to latents (VAE auto-offloads)
            with torch.no_grad():
                latents = pipe.vae.encode(pixel_values).latent_dist.sample()
                latents = latents * pipe.vae.config.scaling_factor
            
            # Add frame dimension: (B, C, F=1, H, W)
            # For 1024x1024 input → latents are [1, 16, 128, 128] → add frame dim [1, 16, 1, 128, 128]
            latents = latents.unsqueeze(2)
            
            # Sample noise and timesteps
            noise = torch.randn_like(latents)
            timesteps = torch.randint(0, pipe.scheduler.config.num_train_timesteps, (1,), device="cuda").long()
            
            # Debug on first iteration
            if epoch == 0 and idx == 0:
                print(f"\n🔍 Debug: x={latents.shape}, t={timesteps.shape}, cap_feats={prompt_embeds.shape}")
            
            # Forward pass (transformer auto-offloads)
            model_output = pipe.transformer(
                x=latents,
                t=timesteps,
                cap_feats=prompt_embeds,
                return_dict=False,
            )
            
            # Get noise prediction
            noise_pred = model_output[0]
            
            # Compute loss
            loss = F.mse_loss(noise_pred.float(), noise.float())
            
            # Backward pass
            loss.backward()
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()
            
            epoch_loss += loss.item()
            batches += 1
            
            # Clear memory aggressively
            del latents, pixel_values, noise, noise_pred, prompt_embeds, model_output
            torch.cuda.empty_cache()
            gc.collect()
            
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

# ============================================================================
# FINAL SAVE
# ============================================================================
print("\n🎉 TRAINING COMPLETE!")
final = f"{OUT_DIR}/luna_vega_final.safetensors"
state_dict = get_peft_model_state_dict(pipe.transformer)
save_file(state_dict, final)
print(f"💾 Saved: {final} ({os.path.getsize(final)/1e6:.1f} MB)")
print(f"⏱️  Total time: {(time.time() - start) / 3600:.1f} hours")
