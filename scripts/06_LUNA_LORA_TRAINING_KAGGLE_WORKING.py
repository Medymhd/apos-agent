# ============================================================================
# LUNA VEGA LoRA TRAINING - KAGGLE EDITION (BASED ON WORKING COLAB VERSION)
# This is a direct port of: LORA_TRAINING_ACTUALLY_WORKING 23.02.2026.py
# 
# PROVEN WORKING CONFIG:
# - Base Model: runwayml/stable-diffusion-v1-5 (universally supported)
# - Optimizer: AdamW8bit (stable, tested)
# - Resolution: 768x768 (proven quality)
# - Network Dim: 128 (good balance)
# - Epochs: 150
# 
# Dataset: 48 ML-selected images from /kaggle/input/datasets/lunavega/
# Time: ~45-60 minutes on Kaggle P100
# ============================================================================

print("🧬 Luna Vega LoRA Training - KAGGLE (WORKING VERSION)")
print("=" * 70)
print("\n✅ BASED ON: LORA_TRAINING_ACTUALLY_WORKING 23.02.2026.py")
print("   → Same proven arguments")
print("   → Same optimizer (AdamW8bit)")
print("   → Same model (SD1.5)")
print("   → Adapted for Kaggle paths")
print("=" * 70)

import os, shutil, subprocess, sys

# ============================================================================
# CELL 1: INSTALL DEPENDENCIES
# ============================================================================
print("\n📦 CELL 1: INSTALLING DEPENDENCIES")
print("=" * 70)

print("\nCleaning and installing PyTorch...")
!pip uninstall -y torch torchvision torchaudio peft accelerate bitsandbytes -q 2>&1 | tail -2
!pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu121 -q

print("\n🔍 Verifying GPU...")
import torch
if not torch.cuda.is_available():
    print("❌ No GPU! Settings → Accelerator → GPU P100")
    exit(1)

print(f"✅ GPU: {torch.cuda.get_device_name(0)} ({torch.cuda.get_device_properties(0).total_memory/1e9:.1f} GB)")

# Install ALL dependencies (EXACT same versions as working Colab script)
print("\n📦 Installing dependencies...")

print("  accelerate==0.28.0...")
!pip install accelerate==0.28.0 -q

print("  peft==0.9.0...")
!pip install peft==0.9.0 -q

print("  transformers==4.39.3...")
!pip install transformers==4.39.3 -q

print("  diffusers==0.26.3...")
!pip install diffusers==0.26.3 -q

print("  safetensors==0.4.2...")
!pip install safetensors==0.4.2 -q

print("  huggingface_hub==0.21.4...")
!pip install huggingface_hub==0.21.4 -q

print("  bitsandbytes==0.43.3 (CRITICAL!)...")
!pip install bitsandbytes==0.43.3 -q

print("  Other requirements...")
!pip install ftfy regex tqdm pillow opencv-python-headless einops albumentations tensorboardX pytorch-lightning==1.9.0 voluptuous open-clip-torch -q

# Clone kohya-ss (to /kaggle/working/ instead of /content/)
print("\n📥 Cloning kohya-ss...")
if os.path.exists("/kaggle/working/sd-scripts"):
    shutil.rmtree("/kaggle/working/sd-scripts")
!git clone -q --depth 1 https://github.com/kohya-ss/sd-scripts.git /kaggle/working/sd-scripts

TRAIN_SCRIPT = "/kaggle/working/sd-scripts/train_network.py"
if os.path.exists(TRAIN_SCRIPT):
    print(f"\n✅ train_network.py found at {TRAIN_SCRIPT}")
else:
    raise FileNotFoundError("Clone failed!")

# Verify imports
print("\n🔍 Verifying imports...")
try:
    import peft
    import accelerate
    import bitsandbytes as bnb
    from accelerate.utils.memory import clear_device_cache
    print(f"✅ peft: {peft.__version__}")
    print(f"✅ accelerate: {accelerate.__version__}")
    print(f"✅ bitsandbytes: {bnb.__version__}")
    print(f"✅ clear_device_cache: OK")
    print("\n✅ ALL DEPENDENCIES INSTALLED CORRECTLY!")
except ImportError as e:
    print(f"❌ Import error: {e}")
    raise

print("\n✅ CELL 1 COMPLETE")
print("=" * 70)

# ============================================================================
# CELL 2: PREPARE DATASET
# ============================================================================
print("\n📁 CELL 2: PREPARING DATASET")
print("=" * 70)

# Setup directories (Kaggle paths)
IMG_DIR = "/kaggle/working/luna_training/images/luna_vega"
OUT_DIR = "/kaggle/working/luna_training/output"
LOG_DIR = "/kaggle/working/luna_training/logs"

os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

print(f"\n📂 Directories created:")
print(f"   Images: {IMG_DIR}")
print(f"   Output: {OUT_DIR}")
print(f"   Logs: {LOG_DIR}")

# Find training data (same logic as before)
def find_training_data():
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
    
    if os.path.exists("/kaggle/input"):
        print(f"\n🔍 Scanning /kaggle/input/...")
        for folder in os.listdir("/kaggle/input"):
            folder_path = os.path.join("/kaggle/input", folder)
            if os.path.isdir(folder_path):
                png_files = [f for f in os.listdir(folder_path) if f.endswith('.png')]
                if png_files:
                    return folder_path, len(png_files)
    
    return None, 0

print(f"\n🔍 Searching for training data...")
TRAIN_INPUT, png_count = find_training_data()

if TRAIN_INPUT and png_count > 0:
    print(f"\n✅ Found: {TRAIN_INPUT}")
    print(f"   Images: {png_count} PNG files")
else:
    print(f"\n❌ No training data found!")
    print(f"   Upload lora_training_data.zip via Kaggle 'Add Data'")
    exit(1)

# Copy images
print(f"\n📸 Copying {png_count} images to {IMG_DIR}...")

copied = 0
for filename in os.listdir(TRAIN_INPUT):
    if filename.endswith('.png'):
        shutil.copy2(os.path.join(TRAIN_INPUT, filename), os.path.join(IMG_DIR, filename))
        copied += 1

print(f"✅ Copied {copied} images")

# Create captions (EXACT same caption format as working script)
print(f"\n📝 Creating captions...")

CAPTION = "luna_vega, beautiful woman, portrait, professional photography, high quality, detailed face, symmetrical features, photorealistic, 8k uhd, soft lighting"

created = 0
for filename in os.listdir(IMG_DIR):
    if filename.endswith('.png'):
        base = os.path.splitext(filename)[0]
        with open(f"{IMG_DIR}/{base}.txt", 'w') as f:
            f.write(CAPTION)
        created += 1

print(f"✅ Created {created} captions")

# Create config (EXACT same config as working script)
CONFIG_PATH = "/kaggle/working/dataset_config.toml"
config_content = f"""[[datasets]]
resolution = 768
batch_size = 1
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

print(f"✅ Config saved: {CONFIG_PATH}")

# Verify
imgs = len([f for f in os.listdir(IMG_DIR) if f.endswith('.png')])
txts = len([f for f in os.listdir(IMG_DIR) if f.endswith('.txt')])
print(f"\n📊 Verification: {imgs} images, {txts} captions, config: ✅")

print("\n✅ CELL 2 COMPLETE")
print("=" * 70)

# ============================================================================
# CELL 3: START TRAINING (EXACT SAME ARGS AS WORKING SCRIPT)
# ============================================================================
print("\n🚀 CELL 3: STARTING TRAINING")
print("=" * 70)

print(f"Images: {imgs}")
print(f"Resolution: 768x768")
print(f"Epochs: 150")
print(f"Optimizer: AdamW8bit")
print(f"Output: {OUT_DIR}/luna_vega_v1.safetensors")
print(f"\n⏳ Will take 45-60 minutes")
print(f"⚠️  DO NOT close this tab!\n")

# EXACT command from working Colab script (just paths changed)
cmd = [
    "python3", TRAIN_SCRIPT,
    "--pretrained_model_name_or_path=runwayml/stable-diffusion-v1-5",
    f"--dataset_config={CONFIG_PATH}",
    f"--output_dir={OUT_DIR}",
    "--output_name=luna_vega_v1",
    "--log_with=tensorboard",
    f"--logging_dir={LOG_DIR}",
    "--log_tracker_name=luna_vega_training",
    "--max_train_epochs=150",
    "--train_batch_size=1",
    "--seed=42",
    "--network_module=networks.lora",
    "--network_dim=128",
    "--network_alpha=64",
    "--learning_rate=1e-4",
    "--lr_scheduler=cosine_with_restarts",
    "--lr_warmup_steps=15",
    "--optimizer_type=AdamW8bit",
    "--max_grad_norm=1.0",
    "--mixed_precision=fp16",
    "--clip_skip=2",  # Critical for SD1.5!
    "--gradient_checkpointing",
    "--save_every_n_epochs=50",
    "--save_last_n_epochs_state=2",
    "--save_model_as=safetensors",
    "--cache_latents",
    "--cache_latents_to_disk",
]

print("📋 Command:")
print(" ".join(cmd[:8]) + "...")
print("\n⏳ Starting...\n")

try:
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    
    epoch_count = 0
    for line in iter(process.stdout.readline, ''):
        if line:
            print(line, end='')
            sys.stdout.flush()
            if "epoch" in line.lower() and "/" in line:
                epoch_count += 1
    
    process.wait()
    
    print(f"\n{'='*70}")
    if process.returncode == 0:
        print(f"🎉🎉🎉 TRAINING COMPLETED! 🎉🎉🎉")
        print(f"{'='*70}")
        print(f"✅ Epochs: {epoch_count}/150")
        print(f"✅ Model: {OUT_DIR}/luna_vega_v1.safetensors")
        
        model_path = f"{OUT_DIR}/luna_vega_v1.safetensors"
        if os.path.exists(model_path):
            size = os.path.getsize(model_path) / (1024*1024)
            print(f"💾 Size: {size:.1f} MB")
    else:
        print(f"❌ FAILED (exit {process.returncode})")
        
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n✅ CELL 3 COMPLETE")
print("=" * 70)

# ============================================================================
# CELL 4: DOWNLOAD MODEL
# ============================================================================
print("\n📥 CELL 4: DOWNLOADING MODEL")
print("=" * 70)

import time
from IPython.display import FileLink

print("\n🔍 Checking output...")
time.sleep(3)

output_file = f"{OUT_DIR}/luna_vega_v1.safetensors"

if os.path.exists(output_file):
    size = os.path.getsize(output_file) / (1024*1024)
    print(f"\n{'='*70}")
    print(f"✅ FOUND: {output_file}")
    print(f"   Size: {size:.1f} MB")
    print(f"{'='*70}")
    
    print(f"\n📥 Download options:")
    print(f"\nOption 1: Direct link")
    display(FileLink(output_file, result_html_prefix="Download: "))
    
    print(f"\nOption 2: Manual")
    print(f"   1. Navigate to: {OUT_DIR}/")
    print(f"   2. Right-click luna_vega_v1.safetensors")
    print(f"   3. Select 'Download'")
    
    print(f"\n💾 Save to: /home/medy/Documents/apos-agent/models/lora/")
    print(f"\n🎉🎉🎉 LUNA VEGA COMPLETE! 🎉🎉🎉")
    print(f"\n✨ CONGRATULATIONS MEDY!")
    print(f"   Luna Vega LoRA is ready to use!")
    print(f"\n📋 NEXT STEPS:")
    print(f"   1. Upload to SeaArt.ai / Tensor.art / CivitAI")
    print(f"   2. Use with SD1.5 models for generation")
    print(f"   3. Trigger word: luna_vega")
else:
    print(f"\n❌ Not found: {output_file}")
    print("\n🔍 Searching...")
    result = subprocess.run(["find", OUT_DIR, "-name", "*.safetensors"], capture_output=True, text=True)
    if result.stdout.strip():
        for f in result.stdout.strip().split('\n'):
            if f:
                print(f"  Found: {f}")
                display(FileLink(f, result_html_prefix="Download: "))
    else:
        print("  No .safetensors files found")
        print("\n⚠️  Training may have failed. Check logs above.")

print("\n✅ CELL 4 COMPLETE")
print("=" * 70)
print("\n🎉 ALL CELLS COMPLETE!")
print("=" * 70)
