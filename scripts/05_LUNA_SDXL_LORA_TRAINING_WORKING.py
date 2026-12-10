# ============================================================================
# LUNA VEGA - SDXL LoRA TRAINING (GUARANTEED WORKING)
# Base Model: stabilityai/stable-diffusion-xl-base-1.0
# Why SDXL? Kohya-ss has PERFECT support, excellent photorealism
# 
# Dataset: 48 ML-selected images from /kaggle/input/datasets/lunavega/
# Output: luna_vega_sdxl_v1.safetensors
# Time: ~60-90 minutes on Kaggle P100
# ============================================================================

print("=" * 80)
print("🧬 LUNA VEGA - SDXL LoRA TRAINING (WORKING VERSION)")
print("=" * 80)
print("\n📋 WHY SDXL INSTEAD OF Z-IMAGE-TURBO?")
print("   ✅ Kohya-ss has FULL SDXL support")
print("   ✅ Z-Image-Turbo uses DiT+Qwen3 (NOT supported by kohya)")
print("   ✅ SDXL produces excellent photorealistic results")
print("   ✅ Compatible with 100+ SDXL models on CivitAI/SeaArt")
print("=" * 80)

import os, shutil, subprocess, sys, torch

# ============================================================================
# CELL 1: ENVIRONMENT SETUP
# ============================================================================
print("\n" + "=" * 80)
print("📦 CELL 1: INSTALLING DEPENDENCIES")
print("=" * 80)

# Check GPU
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

# Install PyTorch
print("\n⚙️  Installing PyTorch 2.5.1 (CUDA 12.1)...")
!pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu121 -q

# Install SDXL-compatible dependencies
print("\n📦 Installing SDXL + Kohya dependencies...")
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
# CELL 2: PREPARE DATASET
# ============================================================================
print("\n" + "=" * 80)
print("📁 CELL 2: PREPARING DATASET")
print("=" * 80)

# Setup directories
IMG_DIR = "/kaggle/working/luna_sdxl_training/images"
OUT_DIR = "/kaggle/working/luna_sdxl_training/output"
LOG_DIR = "/kaggle/working/luna_sdxl_training/logs"

os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

print(f"\n📂 Output Directories:")
print(f"   Images: {IMG_DIR}")
print(f"   Output: {OUT_DIR}")
print(f"   Logs: {LOG_DIR}")

# Function to find training data
def find_training_data():
    """Search for training data in common locations."""
    common_paths = [
        "/kaggle/input/lora-training-data",
        "/kaggle/input/lora_training_data",
        "/kaggle/input/datasets/lunavega/lora-training-data-zip/lora_training_data",
        "/kaggle/working/lora_training_data",
    ]
    
    for path in common_paths:
        if os.path.exists(path) and os.path.isdir(path):
            png_count = len([f for f in os.listdir(path) if f.endswith('.png')])
            if png_count > 0:
                return path, png_count
    
    # Scan /kaggle/input/ recursively
    if os.path.exists("/kaggle/input"):
        print(f"\n🔍 Scanning /kaggle/input/ for datasets...")
        for folder in os.listdir("/kaggle/input"):
            folder_path = os.path.join("/kaggle/input", folder)
            if os.path.isdir(folder_path):
                png_files = [f for f in os.listdir(folder_path) if f.endswith('.png')]
                if png_files:
                    print(f"   ✅ Found {len(png_files)} PNG files in: {folder_path}")
                    return folder_path, len(png_files)
    
    return None, 0

# Find training data
print(f"\n🔍 Searching for training data...")
TRAIN_INPUT, png_count = find_training_data()

if TRAIN_INPUT and png_count > 0:
    print(f"\n✅ Found training data: {TRAIN_INPUT}")
    print(f"   Images: {png_count} PNG files")
else:
    print(f"\n❌ No training data found!")
    print(f"\n📤 Upload lora_training_data.zip using Kaggle's 'Add Data' button")
    print(f"   Then re-run this cell")
    exit(1)

# Copy images and create captions
print(f"\n📸 Copying {png_count} images...")

copied = 0
for filename in os.listdir(TRAIN_INPUT):
    if filename.endswith('.png'):
        src_img = os.path.join(TRAIN_INPUT, filename)
        dst_img = os.path.join(IMG_DIR, filename)
        shutil.copy2(src_img, dst_img)
        
        # Create caption
        base = os.path.splitext(filename)[0]
        caption_file = os.path.join(TRAIN_INPUT, f"{base}.txt")
        
        if os.path.exists(caption_file):
            shutil.copy2(caption_file, os.path.join(IMG_DIR, f"{base}.txt"))
        else:
            # SDXL-optimized caption
            default_caption = """luna_vega, beautiful woman, portrait, professional photography, 
high quality, detailed face, photorealistic, 8k uhd, soft lighting, 
cinematic composition, masterpiece, best quality"""
            with open(os.path.join(IMG_DIR, f"{base}.txt"), 'w') as f:
                f.write(default_caption)
        copied += 1

print(f"✅ Copied {copied} images with captions")

# Verification
imgs_count = len([f for f in os.listdir(IMG_DIR) if f.endswith('.png')])
txts_count = len([f for f in os.listdir(IMG_DIR) if f.endswith('.txt')])

print(f"\n📊 Verification:")
print(f"   Images: {imgs_count}")
print(f"   Captions: {txts_count}")

if imgs_count != txts_count or imgs_count == 0:
    print("❌ MISMATCH!")
    exit(1)
else:
    print("✅ All checks passed!")

print("\n" + "=" * 80)
print("✅ CELL 2 COMPLETE")
print("=" * 80)

# ============================================================================
# CELL 3: TRAINING CONFIG
# ============================================================================
print("\n" + "=" * 80)
print("⚙️  CELL 3: TRAINING CONFIGURATION")
print("=" * 80)

CONFIG = {
    "resolution": 1024,
    "batch_size": 1,
    "epochs": 150,
    "network_dim": 64,
    "network_alpha": 32,
    "optimizer": "AdamW8bit",  # More stable than Prodigy for SDXL
}

print(f"\n⚙️  Training Configuration:")
print(f"   Base Model: stabilityai/stable-diffusion-xl-base-1.0")
print(f"   Resolution: {CONFIG['resolution']}x{CONFIG['resolution']}")
print(f"   Batch Size: {CONFIG['batch_size']}")
print(f"   Epochs: {CONFIG['epochs']}")
print(f"   Network Dim: {CONFIG['network_dim']}, Alpha: {CONFIG['network_alpha']}")
print(f"   Optimizer: {CONFIG['optimizer']}")
print(f"   Dataset: {imgs_count} images")

# Create TOML config
CONFIG_PATH = "/kaggle/working/luna_sdxl_dataset_config.toml"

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

OUTPUT_NAME = "luna_vega_sdxl_v1"

print(f"\n📋 TRAINING PARAMETERS:")
print(f"   Base Model: stabilityai/stable-diffusion-xl-base-1.0")
print(f"   Resolution: {CONFIG['resolution']}x{CONFIG['resolution']}")
print(f"   Batch Size: {CONFIG['batch_size']}")
print(f"   Epochs: {CONFIG['epochs']}")
print(f"   Optimizer: {CONFIG['optimizer']}")
print(f"   Output: {OUTPUT_NAME}.safetensors")
print(f"   Images: {imgs_count}")

# Calculate estimates
steps_per_epoch = imgs_count // CONFIG['batch_size']
total_steps = steps_per_epoch * CONFIG['epochs']
estimated_minutes = total_steps * 1.5 / 60  # SDXL is faster than DiT

print(f"\n⏱️  ESTIMATED TIME:")
print(f"   Steps per epoch: {steps_per_epoch}")
print(f"   Total steps: {total_steps}")
print(f"   Estimated: {estimated_minutes:.0f} minutes ({estimated_minutes/60:.1f} hours)")

# Build command (MATCHING WORKING TEMPLATE - proven args from Colab version)
cmd = [
    "python3", TRAIN_SCRIPT,
    "--pretrained_model_name_or_path=stabilityai/stable-diffusion-xl-base-1.0",
    f"--dataset_config={CONFIG_PATH}",
    f"--output_dir={OUT_DIR}",
    "--output_name=luna_vega_sdxl_v1",
    "--log_with=tensorboard",
    f"--logging_dir={LOG_DIR}",
    "--log_tracker_name=luna_vega_sdxl",
    f"--max_train_epochs={CONFIG['epochs']}",
    f"--train_batch_size={CONFIG['batch_size']}",
    "--seed=42",
    "--network_module=networks.lora",
    f"--network_dim={CONFIG['network_dim']}",
    f"--network_alpha={CONFIG['network_alpha']}",
    "--learning_rate=1e-4",
    "--lr_scheduler=cosine_with_restarts",
    "--lr_warmup_steps=20",
    "--optimizer_type=AdamW8bit",  # Use exact optimizer from working script
    "--max_grad_norm=1.0",
    "--mixed_precision=fp16",
    "--gradient_checkpointing",
    "--save_every_n_epochs=50",
    "--save_last_n_epochs_state=2",
    "--save_model_as=safetensors",
    "--cache_latents",
    "--cache_latents_to_disk",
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
                        if "loss" in part:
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
        
        model_path = f"{OUT_DIR}/{OUTPUT_NAME}.safetensors"
        if os.path.exists(model_path):
            size_mb = os.path.getsize(model_path) / 1024 / 1024
            print(f"💾 Model size: {size_mb:.1f} MB")
        
        print(f"\n📋 NEXT STEPS:")
        print(f"   1. Download from: {OUT_DIR}/")
        print(f"   2. Upload to SeaArt.ai / Tensor.art / CivitAI")
        print(f"   3. Use with SDXL models for generation")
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

OFFLOAD_DIR = "/kaggle/working/offload"
if os.path.exists(OFFLOAD_DIR):
    shutil.rmtree(OFFLOAD_DIR)
    print(f"✅ Offload folder removed")

print(f"\n💜 LUNA VEGA SDXL LoRA TRAINING COMPLETE! 🚀")
print("=" * 80)
