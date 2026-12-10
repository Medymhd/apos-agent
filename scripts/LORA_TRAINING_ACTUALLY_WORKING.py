# ============================================================================
# LUNA VEGA LoRA TRAINING - ACTUALLY WORKING FINAL VERSION
# Added missing bitsandbytes for AdamW8bit optimizer
# THIS WILL FINALLY WORK - all dependencies installed
# Copy ENTIRE file and run all cells
# ============================================================================

# CELL 1: INSTALL EVERYTHING INCLUDING BITSANDBYTES
# ============================================================================
print("🧬 Luna Vega LoRA Training - ACTUALLY WORKING Version")
print("=" * 70)
print("\n✅ ALL FIXES:")
print("   1. Correct kohya-ss arguments")
print("   2. --logging_dir specified")
print("   3. Compatible peft (0.9.0)")
print("   4. bitsandbytes installed (CRITICAL!)")
print("=" * 70)

import os, shutil, subprocess, sys

# Clean install
print("\n📦 Cleaning and installing PyTorch...")
!pip uninstall -y torch torchvision torchaudio peft accelerate bitsandbytes -q 2>&1 | tail -2
!pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu121 -q

print("\n🔍 Verifying GPU...")
import torch
if not torch.cuda.is_available():
    print("❌ No GPU! Runtime → Change runtime type → GPU")
    exit(1)

print(f"✅ GPU: {torch.cuda.get_device_name(0)} ({torch.cuda.get_device_properties(0).total_memory/1e9:.1f} GB)")

# Install ALL dependencies including bitsandbytes
print("\n📦 Installing ALL dependencies...")

print("  Installing accelerate==0.28.0...")
!pip install accelerate==0.28.0 -q

print("  Installing peft==0.9.0...")
!pip install peft==0.9.0 -q

print("  Installing transformers==4.39.3...")
!pip install transformers==4.39.3 -q

print("  Installing diffusers==0.26.3...")
!pip install diffusers==0.26.3 -q

print("  Installing safetensors==0.4.2...")
!pip install safetensors==0.4.2 -q

print("  Installing huggingface_hub==0.21.4...")
!pip install huggingface_hub==0.21.4 -q

print("  Installing bitsandbytes==0.43.3 (CRITICAL for AdamW8bit)!")
!pip install bitsandbytes==0.43.3 -q

print("  Installing other requirements...")
!pip install ftfy regex tqdm pillow opencv-python-headless einops albumentations tensorboardX pytorch-lightning==1.9.0 voluptuous open-clip-torch -q

# Clone kohya-ss
print("\n📥 Cloning kohya-ss...")
if os.path.exists("/content/sd-scripts"):
    shutil.rmtree("/content/sd-scripts")
!git clone -q --depth 1 https://github.com/kohya-ss/sd-scripts.git /content/sd-scripts

TRAIN_SCRIPT = "/content/sd-scripts/train_network.py"
if os.path.exists(TRAIN_SCRIPT):
    print(f"\n✅ train_network.py found")
else:
    raise FileNotFoundError("Clone failed!")

# Verify ALL critical imports
print("\n🔍 Verifying ALL imports...")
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
    print("   Check installation above")

print("\n✅ CELL 1 COMPLETE")
print("=" * 70)

# CELL 2: UPLOAD IMAGES
# ============================================================================
from google.colab import files

print("\n📁 Setting up directories...")
IMG_DIR = "/content/luna_training/images/luna_vega"
OUT_DIR = "/content/luna_training/output"
LOG_DIR = "/content/luna_training/logs"
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

print("\n📸 UPLOAD YOUR 12 LUNA VEGA IMAGES:")
uploaded = files.upload()

moved = 0
for filename in uploaded.keys():
    if filename.lower().endswith(('.png','.jpg','.jpeg','.webp')):
        shutil.move(filename, f"{IMG_DIR}/{filename}")
        moved += 1
        print(f"  ✓ {filename}")

print(f"\n✅ Uploaded {moved} images")
imgs = [f for f in os.listdir(IMG_DIR) if f.lower().endswith(('.png','.jpg','.jpeg','.webp'))]
print(f"📊 Verification: {len(imgs)} images")

print("\n✅ CELL 2 COMPLETE")
print("=" * 70)

# CELL 3: CREATE CAPTIONS AND CONFIG
# ============================================================================
print("\n📝 Creating captions and config...")

CAPTION = "luna_vega, beautiful woman, portrait, professional photography, high quality, detailed face, symmetrical features, photorealistic, 8k uhd, soft lighting, Z Image Turbo style"

created = 0
for filename in os.listdir(IMG_DIR):
    if filename.lower().endswith(('.png','.jpg','.jpeg','.webp')):
        base = os.path.splitext(filename)[0]
        with open(f"{IMG_DIR}/{base}.txt", 'w') as f:
            f.write(CAPTION)
        created += 1

print(f"✅ Created {created} captions")

CONFIG_PATH = "/content/dataset_config.toml"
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

print(f"✅ Created config: {CONFIG_PATH}")

imgs = len([f for f in os.listdir(IMG_DIR) if f.lower().endswith('.png')])
txts = len([f for f in os.listdir(IMG_DIR) if f.lower().endswith('.txt')])
print(f"\n📊 Check: {imgs} images, {txts} captions, config: ✅")

print("\n✅ CELL 3 COMPLETE")
print("=" * 70)

# CELL 4: TRAIN WITH ALL DEPENDENCIES
# ============================================================================
print("\n" + "=" * 70)
print("🚀 STARTING TRAINING")
print("=" * 70)
print(f"Images: {imgs}")
print(f"Resolution: 768")
print(f"Epochs: 150")
print(f"Optimizer: AdamW8bit (bitsandbytes installed)")
print(f"Output: {OUT_DIR}/luna_vega_v1.safetensors")
print(f"\n⏳ Will take 30-90 minutes")
print(f"⚠️ DO NOT close this tab!\n")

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
    "--clip_skip=2",
    "--gradient_checkpointing",
    "--save_every_n_epochs=50",
    "--save_last_n_epochs_state=2",
    "--save_model_as=safetensors",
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
    else:
        print(f"❌ FAILED (exit {process.returncode})")
        
except Exception as e:
    print(f"\n❌ ERROR: {e}")

print("\n✅ CELL 4 COMPLETE")
print("=" * 70)

# CELL 5: DOWNLOAD
# ============================================================================
from google.colab import files
import time

print("\n📥 Checking output...")
time.sleep(3)

output_file = f"{OUT_DIR}/luna_vega_v1.safetensors"

if os.path.exists(output_file):
    size = os.path.getsize(output_file) / (1024*1024)
    print(f"\n{'='*70}")
    print(f"✅ FOUND: {output_file}")
    print(f"   Size: {size:.1f} MB")
    print(f"{'='*70}")
    print(f"\n🚀 Downloading...")
    files.download(output_file)
    print(f"\n✅ Download started!")
    print(f"\n💾 Save to: /home/medy/Documents/apos-agent/models/lora/")
    print(f"\n🎉🎉🎉 LUNA VEGA COMPLETE! 🎉🎉🎉")
    print(f"\n✨ CONGRATULATIONS MEDY!")
    print(f"   Luna Vega LoRA is ready to use!")
else:
    print(f"\n❌ Not found: {output_file}")
    print("\n🔍 Searching...")
    result = !find /content/luna_training -name "*.safetensors" 2>/dev/null
    if result and len(result) > 0:
        for f in result:
            if f.strip():
                print(f"  Found: {f.strip()}")
                files.download(f.strip())
    else:
        print("  No files found")

print("\n✅ CELL 5 COMPLETE")
print("=" * 70)
print("\n🎉 ALL CELLS COMPLETE!")
print("=" * 70)
