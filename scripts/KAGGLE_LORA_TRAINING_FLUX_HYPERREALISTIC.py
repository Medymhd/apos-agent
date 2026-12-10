# ============================================================================
# LUNA VEGA - LoRA TRAINING (FLUX.1 HYPER-REALISTIC)
# Train on 50+ hyper-realistic generated images
# 
# Base Model: Flux.1 Dev (2026 SOTA photorealism)
# Optimizer: Prodigy (auto-tuning for best results)
# Resolution: 1024x1024 (native Flux resolution)
# Network Dim: 64 (optimal for Flux architecture)
# 
# Input: Images from KAGGLE_HYPERREALISTIC_GENERATION.py
# Output: luna_vega_flux_v1.safetensors
# ============================================================================

print("=" * 80)
print("🧬 LUNA VEGA - FLUX.1 LoRA TRAINING")
print("=" * 80)
print("\n📋 SPECIFICATIONS:")
print("   Base Model: Flux.1 Dev (Best-in-class)")
print("   Optimizer: Prodigy (auto-tunes learning rate)")
print("   Resolution: 1024x1024 (native)")
print("   Network Dim: 64 (optimal for Flux)")
print("   Expected Quality: Hyper-realistic, professional grade")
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

# Clean and install dependencies
print("\n🧹 Cleaning previous installations...")
!pip uninstall -y torch torchvision torchaudio peft accelerate transformers diffusers safetensors bitsandbytes -q 2>&1 | tail -3

print("\n⚙️  Installing PyTorch 2.5.1 (CUDA 12.1)...")
!pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu121 -q

print("\n📦 Installing Flux.1 + Kohya dependencies...")

dependencies = [
    "accelerate==0.28.0",
    "peft==0.9.0",
    "transformers==4.39.3",
    "diffusers==0.26.3",
    "safetensors==0.4.2",
    "huggingface_hub==0.21.4",
    "bitsandbytes==0.43.3",
    "ftfy", "regex", "tqdm", "pillow", "opencv-python-headless",
    "einops", "albumentations", "tensorboardX",
    "pytorch-lightning==1.9.0", "voluptuous", "open-clip-torch",
    "toml", "lycoris-lora",
    "protobuf==3.20.3",  # Flux tokenizer
    "sentencepiece",     # Tokenization
    "timm",              # Vision models
]

print(f"\nInstalling {len(dependencies)} packages...")
!pip install accelerate==0.28.0 peft==0.9.0 transformers==4.39.3 diffusers==0.26.3 safetensors==0.4.2 huggingface_hub==0.21.4 bitsandbytes==0.43.3 ftfy regex tqdm pillow opencv-python-headless einops albumentations tensorboardX pytorch-lightning==1.9.0 voluptuous open-clip-torch toml lycoris-lora protobuf==3.20.3 sentencepiece timm -q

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
GEN_DIR = "/kaggle/working/luna_vega_hyperrealistic"
IMG_DIR = "/kaggle/working/luna_training/images"
OUT_DIR = "/kaggle/working/luna_training/output"
LOG_DIR = "/kaggle/working/luna_training/logs"

os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

print(f"\n📂 Directories created:")
print(f"   Images: {IMG_DIR}")
print(f"   Output: {OUT_DIR}")
print(f"   Logs: {LOG_DIR}")

# Copy generated images
print(f"\n📸 Looking for generated images in: {GEN_DIR}/")

if not os.path.exists(GEN_DIR):
    print(f"\n❌ Generated images not found!")
    print(f"   Please run KAGGLE_HYPERREALISTIC_GENERATION.py first")
    exit(1)

# Collect all PNG files
all_images = []
for category in os.listdir(GEN_DIR):
    cat_dir = os.path.join(GEN_DIR, category)
    if os.path.isdir(cat_dir):
        for filename in os.listdir(cat_dir):
            if filename.endswith('.png'):
                all_images.append(os.path.join(cat_dir, filename))

print(f"\n✅ Found {len(all_images)} generated images")

# Copy to training directory and create captions
print(f"\n✍️  Creating captions for all images...")

CAPTION = """luna_vega, stunningly beautiful 24-year-old Mediterranean woman, 
symmetrical face, hazel eyes, full lips, high cheekbones, long dark brown hair, 
athletic curvy physique, professional photography, hyper-realistic, 8k uhd, 
detailed skin texture, cinematic lighting, photorealistic masterpiece"""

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
# CELL 3: CREATE CONFIG
# ============================================================================
print("\n" + "=" * 80)
print("⚙️  CELL 3: TRAINING CONFIGURATION")
print("=" * 80)

# Training parameters
CONFIG = {
    "resolution": 1024,
    "batch_size": 1,  # Flux needs more VRAM
    "epochs": 200,    # More epochs for better learning
    "network_dim": 64,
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

# Create TOML config
CONFIG_PATH = "/kaggle/working/dataset_config.toml"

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

OUTPUT_NAME = "luna_vega_flux_v1"

print(f"\n📋 TRAINING PARAMETERS:")
print(f"   Base Model: black-forest-labs/FLUX.1-dev")
print(f"   Resolution: {CONFIG['resolution']}x{CONFIG['resolution']}")
print(f"   Batch Size: {CONFIG['batch_size']}")
print(f"   Epochs: {CONFIG['epochs']}")
print(f"   Optimizer: {CONFIG['optimizer']}")
print(f"   Output: {OUTPUT_NAME}.safetensors")
print(f"   Images: {imgs_count}")

# Calculate estimates
steps_per_epoch = imgs_count // CONFIG['batch_size']
total_steps = steps_per_epoch * CONFIG['epochs']
estimated_minutes = total_steps * 2.5 / 60

print(f"\n⏱️  ESTIMATED TIME:")
print(f"   Steps per epoch: {steps_per_epoch}")
print(f"   Total steps: {total_steps}")
print(f"   Estimated: {estimated_minutes:.0f} minutes ({estimated_minutes/60:.1f} hours)")

# Build command
cmd = [
    "python3", TRAIN_SCRIPT,
    "--pretrained_model_name_or_path=black-forest-labs/FLUX.1-dev",
    f"--dataset_config={CONFIG_PATH}",
    f"--output_dir={OUT_DIR}",
    f"--output_name={OUTPUT_NAME}",
    "--log_with=tensorboard",
    f"--logging_dir={LOG_DIR}",
    "--log_tracker_name=luna_vega_flux_training",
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
    # Flux-specific flags
    "--flow_matching",
    "--sdpa",
    "--flux_guidance_scale=3.5",
    "--model_prediction_type=flow",
]

print(f"\n📋 Command: {' '.join(cmd[:6])} ...")
print(f"\n{'='*80}")
print("⏳ STARTING TRAINING...")
print(f"{'='*80}\n")

# Execute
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
    else:
        print(f"❌ FAILED (exit {process.returncode})")
        
except KeyboardInterrupt:
    print(f"\n\n⚠️  INTERRUPTED BY USER")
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
print("📥 CELL 5: DOWNLOADING MODEL")
print("=" * 80)

import time
from IPython.display import FileLink

output_file = f"{OUT_DIR}/{OUTPUT_NAME}.safetensors"

print(f"\n🔍 Checking output...")
time.sleep(2)

if os.path.exists(output_file):
    size_mb = os.path.getsize(output_file) / (1024*1024)
    
    print(f"\n{'='*80}")
    print(f"✅ MODEL FOUND!")
    print(f"{'='*80}")
    print(f"📄 File: {output_file}")
    print(f"💾 Size: {size_mb:.1f} MB")
    
    print(f"\n⬇️  DOWNLOAD:")
    display(FileLink(output_file, result_html_prefix="Download: "))
    
    print(f"\n💾 SAVE TO:")
    print(f"   /home/medy/Documents/apos-agent/models/lora/{OUTPUT_NAME}.safetensors")
    
    print(f"\n🎉🎉🎉 LUNA VEGA FLUX LoRA COMPLETE! 🎉🎉🎉")
    print(f"\n✨ NEXT STEPS:")
    print(f"   1. Download the .safetensors file")
    print(f"   2. Upload to SeaArt.ai or use locally")
    print(f"   3. Generate consistent Luna Vega images")
    print(f"   4. Launch across all platforms!")
    
else:
    print(f"\n❌ MODEL NOT FOUND: {output_file}")
    print(f"\n🔍 Searching...")
    result = subprocess.run(["find", OUT_DIR, "-name", "*.safetensors"], capture_output=True, text=True)
    if result.stdout.strip():
        print(f"\n✅ Found:")
        for f in result.stdout.strip().split('\n'):
            if f:
                print(f"   • {f}")
    else:
        print(f"   No .safetensors files found")

print(f"\n{'='*80}")
print("✅ CELL 5 COMPLETE")
print(f"{'='*80}")
print(f"\n🎉 ALL CELLS COMPLETE!")
print(f"{'='*80}\n")
