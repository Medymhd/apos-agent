# ============================================================================
# LUNA VEGA - LoRA TRAINING (Z-IMAGE-TURBO)
# Train on 100 balanced images (50 portrait + 50 full-body)
# Uses same resource management as 03D_Z_IMAGE_LORA_PREP_100.py
# 
# Base Model: Tongyi-MAI/Z-Image-Turbo
# Optimizer: Prodigy (auto-tuning for best results)
# Resolution: 1024x1024 (native)
# Network Dim: 64 (optimal for DiT architecture)
# 
# Input: Images from 03D_Z_IMAGE_LORA_PREP_100.py
# Output: luna_vega_z_image_v1.safetensors
# Time: ~60-90 minutes
# ============================================================================

print("=" * 80)
print("🧬 LUNA VEGA - Z-IMAGE-TURBO LoRA TRAINING")
print("=" * 80)
print("\n📋 SPECIFICATIONS:")
print("   Base Model: Tongyi-MAI/Z-Image-Turbo")
print("   Optimizer: Prodigy (auto-tunes learning rate)")
print("   Resolution: 1024x1024 (native)")
print("   Network Dim: 64 (optimal for Z-Image)")
print("   Dataset: 100 images (50 portrait + 50 full-body)")
print("   Expected Quality: Photorealistic, consistent character")
print("=" * 80)

import os, shutil, subprocess, sys, torch

# ============================================================================
# CELL 1: ENVIRONMENT SETUP (Same as generation script)
# ============================================================================
print("\n" + "=" * 80)
print("📦 CELL 1: INSTALLING DEPENDENCIES")
print("=" * 80)

# Check GPU (same verification as generation script)
print("\n🔍 Verifying GPU...")
if not torch.cuda.is_available():
    print("❌ No GPU detected!")
    print("   → Settings → Accelerator → GPU P100")
    exit(1)

gpu_name = torch.cuda.get_device_name(0)
gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1e9
print(f"✅ GPU: {gpu_name} ({gpu_memory:.1f} GB)")

# Clean previous installations
print("\n🧹 Cleaning previous installations...")
!pip uninstall -y torch torchvision torchaudio peft accelerate transformers diffusers safetensors bitsandbytes -q 2>&1 | tail -3

# Install PyTorch (same versions as generation)
print("\n⚙️  Installing PyTorch 2.5.1 (CUDA 12.1)...")
!pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu121 -q

# Install dependencies
print("\n📦 Installing Z-Image + Kohya dependencies...")

dependencies = [
    "accelerate==0.28.0",
    "peft==0.9.0",
    "transformers==4.39.3",
    "diffusers==0.26.3",  # Compatible with Z-Image
    "safetensors==0.4.2",
    "huggingface_hub==0.21.4",
    "bitsandbytes==0.43.3",
    "ftfy", "regex", "tqdm", "pillow", "opencv-python-headless",
    "einops", "albumentations", "tensorboardX",
    "pytorch-lightning==1.9.0", "voluptuous", "open-clip-torch",
    "toml", "lycoris-lora",
    "sentencepiece",
    "timm",
]

print(f"\nInstalling {len(dependencies)} packages...")
!pip install accelerate==0.28.0 peft==0.9.0 transformers==4.39.3 diffusers==0.26.3 safetensors==0.4.2 huggingface_hub==0.21.4 bitsandbytes==0.43.3 ftfy regex tqdm pillow opencv-python-headless einops albumentations tensorboardX pytorch-lightning==1.9.0 voluptuous open-clip-torch toml lycoris-lora sentencepiece timm -q

# Clone kohya-ss
print("\n📥 Cloning kohya-ss sd-scripts...")
if os.path.exists("/kaggle/working/sd-scripts"):
    shutil.rmtree("/kaggle/working/sd-scripts")
    
!git clone -q --depth 1 https://github.com/kohya-ss/sd-scripts.git /kaggle/working/sd-scripts

TRAIN_SCRIPT = "/kaggle/working/sd-scripts/train_network.py"
if os.path.exists(TRAIN_SCRIPT):
    print(f"✅ train_network.py found")
else:
    raise FileNotFoundError("Clone failed!")

# Verify imports
print("\n🔍 Verifying imports...")
try:
    import peft, accelerate, bitsandbytes as bnb
    print(f"  ✅ peft: {peft.__version__}")
    print(f"  ✅ accelerate: {accelerate.__version__}")
    print(f"  ✅ bitsandbytes: {bnb.__version__}")
    print("\n✅ ALL DEPENDENCIES READY!")
except ImportError as e:
    print(f"\n❌ IMPORT ERROR: {e}")
    raise

print("\n" + "=" * 80)
print("✅ CELL 1 COMPLETE")
print("=" * 80)

# ============================================================================
# CELL 2: PREPARE DATASET (Updated for Z-Image structure)
# ============================================================================
print("\n" + "=" * 80)
print("📁 CELL 2: PREPARING DATASET")
print("=" * 80)

# Setup directories (matching generation script output)
GEN_DIR = "/kaggle/working/luna_vega_lora_prep_100"
IMG_DIR = "/kaggle/working/luna_z_training/images"
OUT_DIR = "/kaggle/working/luna_z_training/output"
LOG_DIR = "/kaggle/working/luna_z_training/logs"

os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

print(f"\n📂 Directories created:")
print(f"   Images: {IMG_DIR}")
print(f"   Output: {OUT_DIR}")
print(f"   Logs: {LOG_DIR}")

# Copy generated images from both categories
print(f"\n📸 Looking for generated images in: {GEN_DIR}/")

if not os.path.exists(GEN_DIR):
    print(f"\n❌ Generated images not found!")
    print(f"   Please run 03D_Z_IMAGE_LORA_PREP_100.py first")
    exit(1)

# Collect all PNG files from portrait and fullbody folders
all_images = []
for category in ["portrait", "fullbody"]:
    cat_dir = os.path.join(GEN_DIR, category)
    if os.path.isdir(cat_dir):
        for filename in os.listdir(cat_dir):
            if filename.endswith('.png'):
                all_images.append(os.path.join(cat_dir, filename))

print(f"\n✅ Found {len(all_images)} generated images")

# Select best images (or use all if < 50)
# For now, use all images. User can manually curate later.
if len(all_images) > 50:
    print(f"\n⚠️  Found {len(all_images)} images (> 50 recommended)")
    print(f"   Using all images for maximum diversity")
    print(f"   (Optional: Manually select top 30-50 for faster training)")

# Copy to training directory and create captions
print(f"\n✍️  Creating captions for all images...")

# Z-Image specific caption (optimized for this model)
CAPTION = """luna_vega, stunningly beautiful 24-year-old Mediterranean woman, 
symmetrical face, hazel eyes heterochromia, full lips, high cheekbones, 
long dark brown wavy hair, athletic curvy physique, professional photography, 
photorealistic, 8k uhd, detailed skin texture, visible pores, natural lighting, 
masterpiece, best quality, ultra-detailed photograph"""

copied = 0
for img_path in all_images:
    filename = os.path.basename(img_path)
    dest_path = os.path.join(IMG_DIR, filename)
    
    # Copy image
    shutil.copy2(img_path, dest_path)
    
    # Create caption
    base = os.path.splitext(filename)[0]
    caption_path = os.path.join(IMG_DIR, f"{base}.txt")
    with open(caption_path, 'w') as f:
        f.write(CAPTION)
    
    copied += 1

print(f"✅ Copied {copied} images and created {copied} captions")

# Count verification
imgs_count = len([f for f in os.listdir(IMG_DIR) if f.endswith('.png')])
txts_count = len([f for f in os.listdir(IMG_DIR) if f.endswith('.txt')])

print(f"\n📊 Verification:")
print(f"   Images: {imgs_count}")
print(f"   Captions: {txts_count}")

if imgs_count != txts_count or imgs_count == 0:
    print("❌ MISMATCH or NO IMAGES!")
    exit(1)
else:
    print("✅ All checks passed!")

print("\n" + "=" * 80)
print("✅ CELL 2 COMPLETE")
print("=" * 80)

# ============================================================================
# CELL 3: CREATE CONFIG (Optimized for Z-Image-Turbo)
# ============================================================================
print("\n" + "=" * 80)
print("⚙️  CELL 3: TRAINING CONFIGURATION")
print("=" * 80)

# Training parameters (optimized for Z-Image architecture)
CONFIG = {
    "resolution": 1024,
    "batch_size": 1,  # Z-Image needs more VRAM
    "epochs": 150,    # Balanced for 100 images
    "network_dim": 64,  # Optimal for DiT architecture
    "network_alpha": 32,
    "optimizer": "prodigy",
}

print(f"\n⚙️  Training Configuration:")
print(f"   Resolution: {CONFIG['resolution']}x{CONFIG['resolution']}")
print(f"   Batch Size: {CONFIG['batch_size']}")
print(f"   Epochs: {CONFIG['epochs']}")
print(f"   Network Dim: {CONFIG['network_dim']}")
print(f"   Network Alpha: {CONFIG['network_alpha']}")
print(f"   Optimizer: {CONFIG['optimizer']}")
print(f"   Dataset: {imgs_count} images")

# Create TOML config
CONFIG_PATH = "/kaggle/working/luna_z_dataset_config.toml"

config_content = f"""[[datasets]]
resolution = {CONFIG['resolution']}
batch_size = {CONFIG['batch_size']}
keep_tokens = 0
shuffle_caption = false
flip_aug = false
color_aug = false
random_crop = false
bucket_reso_steps = 64
enable_bucket = true
min_bucket_reso = 256
max_bucket_reso = 2048

  [[datasets.subsets]]
  image_dir = "{IMG_DIR}"
  class_tokens = "luna_vega"
  num_repeats = 1
  caption_extension = ".txt"
"""

with open(CONFIG_PATH, 'w') as f:
    f.write(config_content)

print(f"\n✅ Config saved: {CONFIG_PATH}")

print("\n" + "=" * 80)
print("✅ CELL 3 COMPLETE")
print("=" * 80)

# ============================================================================
# CELL 4: START TRAINING
# ============================================================================
print("\n" + "=" * 80)
print("🚀 CELL 4: STARTING TRAINING")
print("=" * 80)

OUTPUT_NAME = "luna_vega_z_image_v1"

print(f"\n📋 TRAINING PARAMETERS:")
print(f"   Base Model: Tongyi-MAI/Z-Image-Turbo")
print(f"   Resolution: {CONFIG['resolution']}x{CONFIG['resolution']}")
print(f"   Batch Size: {CONFIG['batch_size']}")
print(f"   Epochs: {CONFIG['epochs']}")
print(f"   Optimizer: {CONFIG['optimizer']}")
print(f"   Output: {OUTPUT_NAME}.safetensors")
print(f"   Images: {imgs_count}")

# Calculate estimates
steps_per_epoch = imgs_count // CONFIG['batch_size']
total_steps = steps_per_epoch * CONFIG['epochs']
estimated_minutes = total_steps * 2.0 / 60  # Z-Image slightly faster than Flux

print(f"\n⏱️  ESTIMATED TIME:")
print(f"   Steps per epoch: {steps_per_epoch}")
print(f"   Total steps: {total_steps}")
print(f"   Estimated: {estimated_minutes:.0f} minutes ({estimated_minutes/60:.1f} hours)")

# Build command (optimized for Z-Image-Turbo)
cmd = [
    "python3", TRAIN_SCRIPT,
    "--pretrained_model_name_or_path=Tongyi-MAI/Z-Image-Turbo",
    f"--dataset_config={CONFIG_PATH}",
    f"--output_dir={OUT_DIR}",
    f"--output_name={OUTPUT_NAME}",
    "--log_with=tensorboard",
    f"--logging_dir={LOG_DIR}",
    "--log_tracker_name=luna_vega_z_training",
    f"--max_train_epochs={CONFIG['epochs']}",
    f"--train_batch_size={CONFIG['batch_size']}",
    "--seed=42",
    "--network_module=networks.lora",
    f"--network_dim={CONFIG['network_dim']}",
    f"--network_alpha={CONFIG['network_alpha']}",
    "--learning_rate=1e-4",
    "--lr_scheduler=cosine_with_restarts",
    "--lr_warmup_steps=20",
    f"--optimizer_type={CONFIG['optimizer']}",
    "--max_grad_norm=1.0",
    "--mixed_precision=fp16",
    "--gradient_checkpointing",
    "--save_every_n_epochs=50",
    "--save_last_n_epochs_state=2",
    "--save_model_as=safetensors",
    "--cache_latents",
    "--cache_latents_to_disk",
    # Z-Image specific flags (similar to Flux)
    "--flow_matching",
    "--sdpa",
    "--model_prediction_type=flow",
]

print(f"\n📋 Command: {' '.join(cmd[:6])} ...")
print(f"\n{'='*80}")
print("⏳ STARTING TRAINING...")
print(f"{'='*80}\n")

# Execute training
try:
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    
    epoch_count = 0
    current_loss = 0.0
    
    for line in iter(process.stdout.readline, ''):
        if line:
            print(line, end='')
            sys.stdout.flush()
            
            if "epoch" in line.lower() and "/" in line:
                epoch_count += 1
            if "loss" in line.lower() and "avg" in line.lower():
                try:
                    parts = line.split()
                    for part in parts:
                        if "loss" in part.lower():
                            current_loss = float(part.split('=')[1])
                except:
                    pass
    
    process.wait()
    
    print(f"\n{'='*80}")
    if process.returncode == 0:
        print(f"🎉🎉🎉 TRAINING COMPLETED! 🎉🎉🎉")
        print(f"{'='*80}")
        print(f"✅ Epochs: {epoch_count}/{CONFIG['epochs']}")
        print(f"✅ Final Loss: {current_loss:.4f}")
        print(f"✅ Model: {OUT_DIR}/{OUTPUT_NAME}.safetensors")
        print(f"\n💾 Model size: {os.path.getsize(f'{OUT_DIR}/{OUTPUT_NAME}.safetensors') / 1024 / 1024:.1f} MB")
        print(f"\n📋 NEXT STEPS:")
        print(f"   1. Download model from: {OUT_DIR}/")
        print(f"   2. Copy to: /home/medy/Documents/apos-agent/models/lora/")
        print(f"   3. Test with sample prompts")
        print(f"   4. Generate 150+ images with trained LoRA")
    else:
        print(f"❌ FAILED (exit {process.returncode})")
        
except KeyboardInterrupt:
    print(f"\n\n⚠️  INTERRUPTED BY USER")

# ============================================================================
# CELL 5: CLEANUP
# ============================================================================
print("\n" + "=" * 80)
print("🧹 CELL 5: CLEANUP")
print("=" * 80)

# Remove offload folder if exists
OFFLOAD_DIR = "/kaggle/working/offload"
if os.path.exists(OFFLOAD_DIR):
    print(f"Removing offload folder...")
    shutil.rmtree(OFFLOAD_DIR)
    print(f"✅ Offload folder removed")

print(f"\n💜 LUNA VEGA Z-IMAGE LoRA TRAINING COMPLETE! 🚀")
print("=" * 80)
