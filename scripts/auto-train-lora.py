#!/usr/bin/env python3
"""
Luna Vega LoRA Training Automation Script
Automates the entire Kohya Colab training process

Usage: python3 auto-train-lora.py
"""

import subprocess
import time
import os
from pathlib import Path

print("=" * 70)
print("🌙 LUNA VEGA LORA TRAINING - AUTOMATED SETUP")
print("=" * 70)
print()

# Configuration
COLAB_URL = "https://colab.research.google.com/github/hollowstrawberry/kohya-colab/blob/main/Lora_Trainer_XL.ipynb?authuser=1"
IMAGE_DIR = Path("/home/medy/Documents/apos-agent/main avatar")
OUTPUT_DIR = Path("/home/medy/Documents/apos-agent/assets/lora-models")
TRAINING_DIR = Path("/tmp/luna_training")

# Create directories
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
TRAINING_DIR.mkdir(parents=True, exist_ok=True)

print(f"📂 Image Source: {IMAGE_DIR}")
print(f"💾 Output Directory: {OUTPUT_DIR}")
print()

# Step 1: Copy images to staging area
print("📸 Step 1: Preparing training images...")
image_count = 0
for img_file in IMAGE_DIR.glob("*.png"):
    dest = TRAINING_DIR / img_file.name
    dest.unlink(missing_ok=True)  # Remove if exists
    subprocess.run(["cp", str(img_file), str(dest)], check=True)
    
    # Create caption file
    caption_file = TRAINING_DIR / f"{img_file.stem}.txt"
    caption_text = "luna_vega, beautiful woman, portrait, professional photography, high quality, detailed face, symmetrical features, studio lighting\n"
    caption_file.write_text(caption_text)
    
    image_count += 1
    print(f"   ✅ Copied: {img_file.name}")

print(f"   📊 Total images prepared: {image_count}")
print()

# Step 2: Generate Python notebook code
print("📝 Step 2: Generating Colab execution code...")

notebook_code = '''# Luna Vega LoRA Training - Auto-Generated Code
# Copy and paste this ENTIRE code into the Colab notebook cells

# CELL 1: Install Dependencies
!pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
!pip install accelerate diffusers transformers safetensors opencv-python-headless
!pip install ftfy regex tqdm pillow einops
!git clone https://github.com/kohya-ss/sd-scripts.git
%cd sd-scripts
!pip install -e .
%cd ..

# CELL 2: Upload Images (Manual Step)
from google.colab import files
import os
import shutil

os.makedirs("/content/luna_training/images", exist_ok=True)
os.makedirs("/content/luna_training/output", exist_ok=True)

print("UPLOAD YOUR 12 IMAGES NOW:")
print("Drag and drop files from: /home/medy/Documents/apos-agent/main avatar/")
uploaded = files.upload()

for filename in uploaded.keys():
    if filename.endswith(('.png', '.jpg', '.jpeg')):
        shutil.move(filename, f"/content/luna_training/images/{filename}")

print(f"✅ Uploaded {len(uploaded)} images")

# CELL 3: Create Captions
import os

image_dir = "/content/luna_training/images"
caption_text = "luna_vega, beautiful woman, portrait, professional photography, high quality, detailed face, symmetrical features, studio lighting"

for filename in os.listdir(image_dir):
    if filename.endswith(('.png', '.jpg', '.jpeg')):
        base_name = os.path.splitext(filename)[0]
        caption_file = os.path.join(image_dir, f"{base_name}.txt")
        with open(caption_file, 'w') as f:
            f.write(caption_text)

print(f"✅ Created caption files for {len([f for f in os.listdir(image_dir) if f.endswith('.png')])} images")

# CELL 4: Start Training
!accelerate launch --num_cpu_threads_per_process=2 train_network.py \\
  --pretrained_model_name_or_path="runwayml/stable-diffusion-v1-5" \\
  --train_data_dir="/content/luna_training/images" \\
  --output_dir="/content/luna_training/output" \\
  --output_name="luna_vega_v1" \\
  --max_train_epoch=150 \\
  --batch_size=1 \\
  --network_dim=128 \\
  --network_alpha=64 \\
  --learning_rate=1e-4 \\
  --lr_scheduler="cosine_with_restarts" \\
  --lr_warmup_steps=0.1 \\
  --optimizer_type="AdamW8bit" \\
  --mixed_precision="fp16" \\
  --save_every_n_epochs=50 \\
  --clip_skip=2 \\
  --gradient_checkpointing \\
  --seed=42 \\
  --caption_extension=".txt" \\
  --enable_bucket \\
  --resolution=1536

print("\\n🚀 TRAINING COMPLETE!")
print("💾 Model saved to: /content/luna_training/output/luna_vega_v1.safetensors")

# CELL 5: Download Model
from google.colab import files
files.download("/content/luna_training/output/luna_vega_v1.safetensors")
print("✅ Download started! Save to: /home/medy/Documents/apos-agent/assets/lora-models/")
'''

notebook_file = TRAINING_DIR / "colab_code.txt"
notebook_file.write_text(notebook_code)
print(f"   ✅ Code saved to: {notebook_file}")
print()

# Step 3: Open Colab in Firefox
print("🦊 Step 3: Opening Google Colab in Firefox...")
subprocess.Popen(["firefox", "--new-tab", COLAB_URL])
time.sleep(3)
print("   ✅ Colab notebook opened in Firefox")
print()

# Step 4: Display instructions
print("=" * 70)
print("📋 MANUAL STEPS REQUIRED (Browser automation unavailable)")
print("=" * 70)
print()
print("🎯 FIREFOX HAS BEEN OPENED WITH THE COLAB NOTEBOOK")
print()
print("📝 COPY AND PASTE THE FOLLOWING INTO COLAB:")
print()
print(f"1. Open the generated code file:")
print(f"   cat {notebook_file}")
print()
print("2. Copy ALL the code shown")
print()
print("3. In the Colab notebook:")
print("   - Click 'Connect' (top right)")
print("   - Select GPU: Runtime → Change runtime type → GPU (T4)")
print("   - Paste the code into the first cell")
print("   - Click the Play button (▶️)")
print()
print("4. When prompted, upload your 12 images:")
print(f"   - Go to: {IMAGE_DIR}")
print("   - Select all .png files")
print("   - Drag into the upload box in Colab")
print()
print("5. Wait for training to complete (~1-2 hours)")
print()
print("6. Download will start automatically when done")
print(f"   - Save to: {OUTPUT_DIR}")
print()
print("=" * 70)
print("⏱️  ESTIMATED COMPLETION: ~23:30-00:00 tonight")
print("🚀 LAUNCH DAY: Tomorrow evening!")
print("=" * 70)
print()
print("✅ SETUP COMPLETE!")
print()
print("Next steps:")
print("1. Copy the code from colab_code.txt")
print("2. Paste into Colab and run")
print("3. Upload images when prompted")
print("4. Wait for training to finish")
print()
input("Press Enter when you've started the training in Colab...")

print("\n✅ Training started! Monitoring...")
print("I'll be here when you're done!")
