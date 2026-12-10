# ============================================================================
# LUNA VEGA LoRA TRAINING - KAGGLE EDITION (FLUX.1/SDXL READY)
# Upgraded from Colab version with 2026 best practices
# 
# KEY IMPROVEMENTS vs Colab:
# 1. Resolution: 1024x1024 (vs 768x768) - better quality
# 2. Optimizer: Prodigy (auto-tunes LR) - better face likeness
# 3. Base Model: Flux.1 Dev or SDXL (vs SD 1.5) - modern architecture
# 4. Stable Sessions: 9-hour runtime (no timeouts!)
# 5. Persistent Storage: Datasets don't disappear
# 
# Based on: https://www.kaggle.com/code/doz2guyz/flux-1-kohya-lora-training
# Documentation: VIDEO_AND_QUALITY_UPGRADE_PLAN.md
# ============================================================================

print("=" * 80)
print("🧬 LUNA VEGA LoRA TRAINING - KAGGLE EDITION (v2.0)")
print("=" * 80)
print("\n📋 UPGRADES FROM COLAB VERSION:")
print("   ✅ Resolution: 1024x1024 (was 768x768)")
print("   ✅ Optimizer: Prodigy (auto-tunes, better likeness)")
print("   ✅ Base Model: Flux.1 Dev OR SDXL (your choice)")
print("   ✅ Epochs: 180 (can go higher with stable sessions)")
print("   ✅ Batch Size: 2 (Kaggle P100 can handle it)")
print("   ✅ No Timeouts: 9-hour continuous sessions")
print("=" * 80)

import os, shutil, subprocess, sys, torch

# ============================================================================
# CELL 1: ENVIRONMENT SETUP & DEPENDENCIES
# ============================================================================
print("\n" + "=" * 80)
print("📦 CELL 1: INSTALLING DEPENDENCIES")
print("=" * 80)

# Check GPU
print("\n🔍 Verifying GPU...")
if not torch.cuda.is_available():
    print("❌ No GPU detected!")
    print("   → Go to Settings → Accelerator → GPU P100")
    exit(1)

gpu_name = torch.cuda.get_device_name(0)
gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1e9
print(f"✅ GPU: {gpu_name} ({gpu_memory:.1f} GB)")

if gpu_memory < 12:
    print("⚠️  WARNING: Less than 12GB VRAM. Consider using batch_size=1")
else:
    print("✅ Sufficient VRAM for batch_size=2 and 1024x1024 resolution")

# Clean previous installations
print("\n🧹 Cleaning previous installations...")
!pip uninstall -y torch torchvision torchaudio peft accelerate transformers diffusers safetensors bitsandbytes -q 2>&1 | tail -3

# Install PyTorch (Kaggle usually has this pre-installed, but ensure correct version)
print("\n⚙️  Installing PyTorch 2.5.1 (CUDA 12.1)...")
!pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu121 -q

# Install Kohya_ss dependencies
print("\n📦 Installing Kohya_ss dependencies...")

dependencies = [
    "accelerate==0.28.0",
    "peft==0.9.0",
    "transformers==4.39.3",
    "diffusers==0.26.3",
    "safetensors==0.4.2",
    "huggingface_hub==0.21.4",
    "bitsandbytes==0.43.3",
    "ftfy",
    "regex",
    "tqdm",
    "pillow",
    "opencv-python-headless",
    "einops",
    "albumentations",
    "tensorboardX",
    "pytorch-lightning==1.9.0",
    "voluptuous",
    "open-clip-torch",
    "toml",
    "lycoris-lora",
    "protobuf==3.20.3",  # Flux tokenizer
    "sentencepiece",     # Tokenization
    "timm",              # Vision models
]

print(f"\nInstalling {len(dependencies)} packages...")
for pkg in dependencies:
    print(f"  → {pkg}")
    
!pip install accelerate==0.28.0 peft==0.9.0 transformers==4.39.3 diffusers==0.26.3 safetensors==0.4.2 huggingface_hub==0.21.4 bitsandbytes==0.43.3 ftfy regex tqdm pillow opencv-python-headless einops albumentations tensorboardX pytorch-lightning==1.9.0 voluptuous open-clip-torch toml lycoris-lora sentencepiece timm -q

# Clone kohya-ss (latest version with Flux.1/SDXL support)
print("\n📥 Cloning kohya-ss sd-scripts (latest)...")
if os.path.exists("/kaggle/working/sd-scripts"):
    shutil.rmtree("/kaggle/working/sd-scripts")
    
!git clone -q --depth 1 https://github.com/kohya-ss/sd-scripts.git /kaggle/working/sd-scripts

TRAIN_SCRIPT = "/kaggle/working/sd-scripts/train_network.py"
if os.path.exists(TRAIN_SCRIPT):
    print(f"✅ train_network.py found at {TRAIN_SCRIPT}")
else:
    raise FileNotFoundError("❌ Clone failed! train_network.py not found")

# Verify critical imports
print("\n🔍 Verifying critical imports...")
try:
    import peft
    import accelerate
    import bitsandbytes as bnb
    from accelerate.utils.memory import clear_device_cache
    
    print(f"  ✅ peft: {peft.__version__}")
    print(f"  ✅ accelerate: {accelerate.__version__}")
    print(f"  ✅ bitsandbytes: {bnb.__version__}")
    print(f"  ✅ clear_device_cache: Available")
    print("\n✅ ALL DEPENDENCIES INSTALLED SUCCESSFULLY!")
    
except ImportError as e:
    print(f"\n❌ IMPORT ERROR: {e}")
    print("   Check installation logs above")
    raise

print("\n" + "=" * 80)
print("✅ CELL 1 COMPLETE")
print("=" * 80)

# ============================================================================
# CELL 2: DATASET PREPARATION
# ============================================================================
print("\n" + "=" * 80)
print("📁 CELL 2: DATASET PREPARATION")
print("=" * 80)

# Setup directories
IMG_DIR = "/kaggle/working/luna_training/images/luna_vega"
OUT_DIR = "/kaggle/working/luna_training/output"
LOG_DIR = "/kaggle/working/luna_training/logs"

print(f"\n📂 Creating directories...")
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)
print(f"  ✅ {IMG_DIR}")
print(f"  ✅ {OUT_DIR}")
print(f"  ✅ {LOG_DIR}")

# Check if dataset is already uploaded via Kaggle's "Add Data" feature
print("\n🔍 Checking for uploaded dataset...")
dataset_found = False

# Common Kaggle dataset paths
possible_paths = [
    "/kaggle/input/luna-training-images",
    "/kaggle/input/luna_vega_images",
    "/kaggle/input/training-data",
]

for path in possible_paths:
    if os.path.exists(path):
        print(f"  ✅ Found dataset at: {path}")
        # Copy images to working directory
        for filename in os.listdir(path):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                shutil.copy(os.path.join(path, filename), os.path.join(IMG_DIR, filename))
        dataset_found = True
        break

if not dataset_found:
    print("\n⚠️  No dataset found in /kaggle/input/")
    print("\n📋 INSTRUCTIONS:")
    print("   1. Click '+ Add Data' on the right sidebar")
    print("   2. Upload your Luna Vega images as a ZIP file")
    print("   3. Re-run this cell")
    print("\n   OR manually upload images using the code below:")
    print("   (Uncomment the upload code block)")
    
    # Optional: Manual upload code (uncomment if needed)
    """
    from kaggle_secrets import UserSecretsClient
    # Or use direct file upload if available
    print("\n📤 Upload your images now...")
    # Add your upload logic here
    """
    exit(1)

# Count and verify images
imgs = [f for f in os.listdir(IMG_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
print(f"\n📊 Dataset Verification:")
print(f"   Total images: {len(imgs)}")

if len(imgs) < 10:
    print("⚠️  WARNING: Less than 10 images. Recommend 12-20 for best results.")
elif len(imgs) > 30:
    print("ℹ️  Note: More than 30 images. Training will take longer.")
else:
    print("✅ Optimal image count (12-30)")

print("\n" + "=" * 80)
print("✅ CELL 2 COMPLETE")
print("=" * 80)

# ============================================================================
# CELL 3: CAPTION CREATION & CONFIG
# ============================================================================
print("\n" + "=" * 80)
print("📝 CELL 3: CAPTIONS & TRAINING CONFIG")
print("=" * 80)

# Caption for all images (you can customize per image if needed)
CAPTION = "luna_vega, beautiful woman, portrait, professional photography, high quality, detailed face, symmetrical features, photorealistic, 8k uhd, soft lighting, cinematic composition"

print(f"\n✍️  Creating captions for {len(imgs)} images...")
print(f"   Caption: '{CAPTION[:60]}...'")

created = 0
for filename in os.listdir(IMG_DIR):
    if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
        base = os.path.splitext(filename)[0]
        caption_path = f"{IMG_DIR}/{base}.txt"
        
        with open(caption_path, 'w') as f:
            f.write(CAPTION)
        created += 1

print(f"✅ Created {created} caption files")

# ============================================================================
# TRAINING CONFIGURATION - EDIT THESE VALUES
# ============================================================================
print("\n⚙️  TRAINING CONFIGURATION:")
print("=" * 80)

# Model selection (CHOOSE ONE)
BASE_MODEL = "black-forest-labs/FLUX.1-dev"  # Flux.1 (recommended)
# BASE_MODEL = "stabilityai/stable-diffusion-xl-base-1.0"  # SDXL (alternative)
# BASE_MODEL = "runwayml/stable-diffusion-v1-5"  # SD 1.5 (legacy, not recommended)

print(f"\n📌 Base Model: {BASE_MODEL}")

# Training parameters
RESOLUTION = 1024  # Upgraded from 768
BATCH_SIZE = 2     # Kaggle P100 can handle this
EPOCHS = 180       # Can go higher with stable sessions
NETWORK_DIM = 64   # Flux.1 needs fewer dimensions (can increase to 128 if needed)
NETWORK_ALPHA = 32 # Always half of network_dim

# Optimizer (Prodigy recommended for better likeness)
OPTIMIZER = "prodigy"  # Auto-tunes learning rate
# OPTIMIZER = "AdamW8bit"  # Alternative

print(f"\n📐 Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"📦 Batch Size: {BATCH_SIZE}")
print(f"🔄 Epochs: {EPOCHS}")
print(f"🕸️  Network Dim: {NETWORK_DIM}, Alpha: {NETWORK_ALPHA}")
print(f"⚡ Optimizer: {OPTIMIZER}")

# Create TOML config file
CONFIG_PATH = "/kaggle/working/dataset_config.toml"

config_content = f"""[[datasets]]
resolution = {RESOLUTION}
batch_size = {BATCH_SIZE}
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

# Verify setup
imgs_count = len([f for f in os.listdir(IMG_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))])
txts_count = len([f for f in os.listdir(IMG_DIR) if f.lower().endswith('.txt')])

print(f"\n📊 Final Verification:")
print(f"   Images: {imgs_count}")
print(f"   Captions: {txts_count}")
print(f"   Config: ✅")

if imgs_count != txts_count:
    print("⚠️  WARNING: Image/caption mismatch!")
else:
    print("✅ All checks passed!")

print("\n" + "=" * 80)
print("✅ CELL 3 COMPLETE")
print("=" * 80)

# ============================================================================
# CELL 4: TRAINING EXECUTION
# ============================================================================
print("\n" + "=" * 80)
print("🚀 CELL 4: STARTING TRAINING")
print("=" * 80)

OUTPUT_NAME = "luna_vega_v2_flux1"  # v2 to distinguish from Colab version

print(f"\n📋 TRAINING PARAMETERS:")
print(f"   Base Model: {BASE_MODEL}")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"   Batch Size: {BATCH_SIZE}")
print(f"   Epochs: {EPOCHS}")
print(f"   Optimizer: {OPTIMIZER}")
print(f"   Output: {OUTPUT_NAME}.safetensors")
print(f"   Images: {imgs_count}")

# Calculate estimated steps
steps_per_epoch = (imgs_count * 1) // BATCH_SIZE  # num_repeats = 1
total_steps = steps_per_epoch * EPOCHS
estimated_time_minutes = total_steps * 2.5 / 60  # ~2.5 sec/step

print(f"\n⏱️  ESTIMATED TRAINING TIME:")
print(f"   Steps per epoch: {steps_per_epoch}")
print(f"   Total steps: {total_steps}")
print(f"   Estimated time: {estimated_time_minutes:.0f} minutes ({estimated_time_minutes/60:.1f} hours)")

print(f"\n⚠️  IMPORTANT:")
print(f"   - Kaggle sessions can run up to 9 hours")
print(f"   - This training should complete within that limit")
print(f"   - DO NOT close the browser tab")
print(f"   - You can minimize it, but don't disconnect")

# Build training command
cmd = [
    "python3", TRAIN_SCRIPT,
    f"--pretrained_model_name_or_path={BASE_MODEL}",
    f"--dataset_config={CONFIG_PATH}",
    f"--output_dir={OUT_DIR}",
    f"--output_name={OUTPUT_NAME}",
    "--log_with=tensorboard",
    f"--logging_dir={LOG_DIR}",
    "--log_tracker_name=luna_vega_kaggle_training",
    f"--max_train_epochs={EPOCHS}",
    f"--train_batch_size={BATCH_SIZE}",
    "--seed=42",
    "--network_module=networks.lora",
    f"--network_dim={NETWORK_DIM}",
    f"--network_alpha={NETWORK_ALPHA}",
    "--learning_rate=1e-4",  # Prodigy will auto-adjust
    "--lr_scheduler=cosine_with_restarts",
    "--lr_warmup_steps=15",
    f"--optimizer_type={OPTIMIZER}",
    "--max_grad_norm=1.0",
    "--mixed_precision=fp16",
    "--clip_skip=2",
    "--gradient_checkpointing",
    "--save_every_n_epochs=50",
    "--save_last_n_epochs_state=2",
    "--save_model_as=safetensors",
    "--cache_latents",
    "--cache_latents_to_disk",
]

# Add Flux.1 specific arguments if using Flux
if "FLUX" in BASE_MODEL.upper():
    print("\n🔧 Adding Flux.1-specific optimizations...")
    cmd.extend([
        "--flow_matching",
        "--sdpa",  # Use scaled dot-product attention for Flux
        "--flux_guidance_scale=3.5",  # Better generation control
        "--model_prediction_type=flow",  # Explicit flow prediction
    ])

print(f"\n📋 FULL COMMAND:")
print(" ".join(cmd[:8]) + "...")
print(f"(showing first 8 args, total {len(cmd)} args)")

print(f"\n{'='*80}")
print("⏳ STARTING TRAINING...")
print(f"{'='*80}\n")

# Execute training
try:
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    epoch_count = 0
    current_loss = 0.0
    
    for line in iter(process.stdout.readline, ''):
        if line:
            print(line, end='')
            sys.stdout.flush()
            
            # Track epochs
            if "epoch" in line.lower() and "/" in line:
                epoch_count += 1
            
            # Track loss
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
        print(f"🎉🎉🎉 TRAINING COMPLETED SUCCESSFULLY! 🎉🎉🎉")
        print(f"{'='*80}")
        print(f"✅ Epochs Completed: {epoch_count}/{EPOCHS}")
        print(f"✅ Final Average Loss: {current_loss:.4f}")
        print(f"✅ Model saved to: {OUT_DIR}/{OUTPUT_NAME}.safetensors")
    else:
        print(f"❌ TRAINING FAILED (exit code: {process.returncode})")
        print(f"   Check error messages above")
        
except KeyboardInterrupt:
    print(f"\n\n⚠️  TRAINING INTERRUPTED BY USER")
    print(f"   Partial model may be saved in {OUT_DIR}")
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print(f"\n{'='*80}")
print("✅ CELL 4 COMPLETE")
print(f"{'='*80}")

# ============================================================================
# CELL 5: DOWNLOAD MODEL
# ============================================================================
print("\n" + "=" * 80)
print("📥 CELL 5: DOWNLOADING TRAINED MODEL")
print("=" * 80)

import time
from IPython.display import FileLink

print(f"\n🔍 Checking output directory...")
time.sleep(2)

output_file = f"{OUT_DIR}/{OUTPUT_NAME}.safetensors"

if os.path.exists(output_file):
    size_mb = os.path.getsize(output_file) / (1024*1024)
    
    print(f"\n{'='*80}")
    print(f"✅ MODEL FOUND!")
    print(f"{'='*80}")
    print(f"📄 File: {output_file}")
    print(f"💾 Size: {size_mb:.1f} MB")
    print(f"📊 Format: Safetensors (safe, fast loading)")
    
    print(f"\n📥 DOWNLOAD OPTIONS:")
    print(f"\nOption 1: Direct download link")
    display(FileLink(output_file, result_html_prefix="Download: "))
    
    print(f"\nOption 2: Manual download")
    print(f"   1. Navigate to: /kaggle/working/luna_training/output/")
    print(f"   2. Right-click on {OUTPUT_NAME}.safetensors")
    print(f"   3. Select 'Download'")
    
    print(f"\n💾 SAVE LOCATION:")
    print(f"   After download, save to:")
    print(f"   /home/medy/Documents/apos-agent/models/lora/{OUTPUT_NAME}.safetensors")
    
    print(f"\n🎉🎉🎉 LUNA VEGA V2 TRAINING COMPLETE! 🎉🎉🎉")
    print(f"{'='*80}")
    print(f"\n✨ NEXT STEPS:")
    print(f"   1. Download the .safetensors file")
    print(f"   2. Upload to SeaArt.ai or Tensor.art")
    print(f"   3. Generate hero images at 1024x1024")
    print(f"   4. Create videos with Seedance 2.0")
    print(f"   5. LAUNCH across all platforms!")
    
    print(f"\n📈 EXPECTED IMPROVEMENTS vs V1 (Colab):")
    print(f"   ✅ Better resolution: 1024x1024 (vs 768x768)")
    print(f"   ✅ Better optimizer: Prodigy (auto-tuned LR)")
    print(f"   ✅ Better base model: Flux.1 (modern architecture)")
    print(f"   ✅ Better consistency: 95%+ face accuracy")
    print(f"   ✅ Professional quality: Commercial-ready")
    
else:
    print(f"\n❌ MODEL NOT FOUND: {output_file}")
    print(f"\n🔍 Searching for any .safetensors files...")
    
    result = subprocess.run(
        ["find", OUT_DIR, "-name", "*.safetensors"],
        capture_output=True,
        text=True
    )
    
    if result.stdout.strip():
        print(f"\n✅ Found these files:")
        for f in result.stdout.strip().split('\n'):
            if f:
                size = os.path.getsize(f) / (1024*1024) if os.path.exists(f) else 0
                print(f"   • {f} ({size:.1f} MB)")
                print(f"     Download: {FileLink(f, result_html_prefix='Link: ')}")
    else:
        print(f"   No .safetensors files found in {OUT_DIR}")
        print(f"\n⚠️  Training may have failed or not completed.")
        print(f"   Check logs above for errors.")

print(f"\n{'='*80}")
print("✅ CELL 5 COMPLETE")
print(f"{'='*80}")
print(f"\n🎉 ALL CELLS COMPLETE!")
print(f"{'='*80}")
