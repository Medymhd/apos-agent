# ============================================================================
# LUNA VEGA - SDXL TURBO LoRA TRAINING (16GB GPU OPTIMIZED)
# ============================================================================
# CHANGELOG:
# [2026-03-01 23:30] Created for 16GB GPUs (P100, T4, local)
# Z-Image-Turbo won't fit on 16GB - SDXL is the alternative
# ============================================================================

print("=" * 80)
print("🧬 LUNA VEGA - SDXL TURBO LoRA TRAINING (16GB GPU)")
print("=" * 80)

import os, torch, time, gc
from PIL import Image
from diffusers import StableDiffusionXLPipeline, UNet2DConditionModel
from diffusers.optimization import get_scheduler
from peft import LoraConfig, get_peft_model_state_dict
from safetensors.torch import save_file
import torch.nn.functional as F

# Memory optimization
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'

HF_TOKEN = os.environ.get("HF_TOKEN", "")
os.environ['HF_TOKEN'] = HF_TOKEN

# ============================================================================
# CONFIG - Optimized for 16GB
# ============================================================================
CONFIG = {
    "pretrained_model": "stabilityai/sdxl-turbo",  # Smaller than Z-Image
    "resolution": 512,  # SDXL Turbo native resolution
    "epochs": 150,
    "lr": 1e-4,
    "lora_rank": 16,
    "lora_alpha": 8,
    "target_modules": ["to_q", "to_k", "to_v", "to_out.0"],
}

IMG_DIR = "/kaggle/working/luna_sdxl/images"
OUT_DIR = "/kaggle/working/luna_sdxl/output"
TRAIN_INPUT = "/kaggle/input/datasets/lunavega/lvtrainingdata-zip"

os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

# ============================================================================
# LOAD DATA
# ============================================================================
print("\n📁 Loading data...")

import glob
png_files = glob.glob(f"{TRAIN_INPUT}/**/*.png", recursive=True)

if not png_files:
    print(f"❌ No PNG files found in {TRAIN_INPUT}")
    exit(1)

print(f"✅ Found {len(png_files)} images")

images = []
captions = []
for img_path in sorted(png_files):
    filename = os.path.basename(img_path)
    os.system(f"cp '{img_path}' '{IMG_DIR}/{filename}'")
    images.append(Image.open(img_path).convert('RGB'))
    
    caption_path = img_path.replace('.png', '.txt')
    if os.path.exists(caption_path):
        captions.append(open(caption_path).read().strip())
    else:
        captions.append("luna_vega, beautiful woman, portrait, high quality")

print(f"✅ Loaded {len(images)} images")

# ============================================================================
# LOAD MODEL
# ============================================================================
print("\n📦 Loading SDXL Turbo...")

pipe = StableDiffusionXLPipeline.from_pretrained(
    CONFIG["pretrained_model"],
    torch_dtype=torch.float16,  # FP16 instead of BF16
    variant="fp16",
    token=HF_TOKEN,
)

# Memory optimizations
pipe.enable_model_cpu_offload()
pipe.enable_vae_slicing()

print(f"✅ Model loaded with CPU offload")

# ============================================================================
# SETUP LORA
# ============================================================================
print("\n🔧 Setting up LoRA...")

lora_config = LoraConfig(
    r=CONFIG["lora_rank"],
    lora_alpha=CONFIG["lora_alpha"],
    target_modules=CONFIG["target_modules"],
)

pipe.unet.add_adapter(lora_config)
pipe.unet.train()

params = [p for p in pipe.unet.parameters() if p.requires_grad]
print(f"✅ LoRA setup | Trainable params: {len(params)}")

# ============================================================================
# OPTIMIZER
# ============================================================================
print("\n⚙️ Setting up optimizer...")

try:
    import bitsandbytes as bnb
    optimizer = bnb.optim.AdamW8bit(params, lr=CONFIG["lr"])
    print("   ✅ Using 8-bit Adam")
except:
    optimizer = torch.optim.AdamW(params, lr=CONFIG["lr"])
    print("   ⚠️ Using standard AdamW")

scheduler = get_scheduler(
    "cosine_with_restarts",
    optimizer,
    num_warmup_steps=10,
    num_training_steps=len(images)*CONFIG["epochs"]
)

# ============================================================================
# TRAINING
# ============================================================================
print(f"\n🚀 STARTING TRAINING ({len(images)} images, {CONFIG['epochs']} epochs)...")
print(f"   Resolution: {CONFIG['resolution']}x{CONFIG['resolution']}")
print(f"   Model: {CONFIG['pretrained_model']}")
start = time.time()

for epoch in range(CONFIG["epochs"]):
    pipe.unet.train()
    epoch_loss = 0.0
    batches = 0
    
    for idx in range(len(images)):
        try:
            # Encode prompt
            prompt_embeds = pipe.encode_prompt(
                prompt=captions[idx],
                device="cuda",
                num_images_per_prompt=1,
            )[0]
            
            # Preprocess image
            img = images[idx]
            pixel_values = pipe.image_processor.preprocess(
                img, CONFIG["resolution"], CONFIG["resolution"]
            )
            pixel_values = pixel_values.to(dtype=torch.float16, device="cuda")
            
            # Encode to latents
            with torch.no_grad():
                latents = pipe.vae.encode(pixel_values).latent_dist.sample()
                latents = latents * pipe.vae.config.scaling_factor
            
            # Sample noise and timesteps (SDXL Turbo uses 1-4 steps)
            noise = torch.randn_like(latents)
            timesteps = torch.randint(
                0, pipe.scheduler.config.num_train_timesteps,
                (1,), device="cuda"
            ).long()
            
            # Forward pass
            noise_pred = pipe.unet(
                latents,
                timesteps,
                encoder_hidden_states=prompt_embeds,
            ).sample
            
            # Loss
            loss = F.mse_loss(noise_pred.float(), noise.float())
            
            # Backward
            loss.backward()
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()
            
            epoch_loss += loss.item()
            batches += 1
            
            # Cleanup
            del latents, pixel_values, noise, noise_pred, prompt_embeds
            torch.cuda.empty_cache()
            gc.collect()
            
        except Exception as e:
            print(f"⚠️ Error at idx {idx}: {e}")
            continue
    
    # Epoch end
    avg_loss = epoch_loss / max(batches, 1)
    elapsed = (time.time() - start) / 60
    eta = (CONFIG["epochs"] - epoch - 1) * (elapsed / max(epoch + 1, 1))
    
    print(f"✅ Epoch {epoch+1:3d}/{CONFIG['epochs']} | Loss: {avg_loss:.4f} | {elapsed:.1f}m | ETA: {eta:.0f}m")
    
    if (epoch+1) % 25 == 0:
        path = f"{OUT_DIR}/luna_vega_sdxl_epoch{epoch+1}.safetensors"
        state_dict = get_peft_model_state_dict(pipe.unet)
        save_file(state_dict, path)
        print(f"   💾 Saved: {path}")

# Final save
print("\n🎉 TRAINING COMPLETE!")
final = f"{OUT_DIR}/luna_vega_sdxl_final.safetensors"
state_dict = get_peft_model_state_dict(pipe.unet)
save_file(state_dict, final)
print(f"💾 Saved: {final}")
print(f"⏱️ Total: {(time.time() - start) / 3600:.1f} hours")
