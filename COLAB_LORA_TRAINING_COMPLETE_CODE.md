# 🚀 LUNA VEGA LoRA TRAINING - COMPLETE COLAB CODE

**Copy and paste this entire code into a NEW Google Colab notebook**

## STEP 1: Create New Colab
1. Go to: https://colab.research.google.com
2. Click "New Notebook"
3. Copy ALL the code below into the first cell
4. Run it (Shift+Enter or click play button)

---

## COMPLETE TRAINING CODE:

```python
# ============================================================================
# CELL 1: INSTALL DEPENDENCIES (Run this first - takes 5-10 minutes)
# ============================================================================

!pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
!pip install accelerate diffusers transformers safetensors
!pip install ftfy regex tqdm pillow opencv-python
!pip install einops albumentations tensorboardX
!pip install pytorch-lightning==1.9.0
!pip install voluptuous open-clip-torch
!pip install git+https://github.com/kohya-ss/sd-scripts.git

print("✅ All dependencies installed!")

# ============================================================================
# CELL 2: UPLOAD LUNA VEGA IMAGES (Run this second)
# ============================================================================

from google.colab import files
import os
import shutil

# Create directories
os.makedirs("/content/luna_training/images", exist_ok=True)
os.makedirs("/content/luna_training/output", exist_ok=True)

print("📁 Upload your 12 Luna Vega images:")
print("Navigate to: /home/medy/Documents/apos-agent/main avatar/")
print("Select all 12 PNG files and upload")
print("")

uploaded = files.upload()

# Move uploaded files to training folder
count = 0
for filename in uploaded.keys():
    if filename.endswith(('.png', '.jpg', '.jpeg', '.webp')):
        dest = f"/content/luna_training/images/{filename}"
        shutil.move(filename, dest)
        count += 1
        print(f"✓ Moved: {filename}")

print(f"\n✅ Successfully uploaded {count} images!")
print(f"Images saved to: /content/luna_training/images/")

# List uploaded images
print("\n📸 Uploaded images:")
for img in sorted(os.listdir("/content/luna_training/images")):
    print(f"  - {img}")

# ============================================================================
# CELL 3: CREATE CAPTION FILES (Run this third)
# ============================================================================

import os

image_dir = "/content/luna_training/images"
caption_text = "luna_vega, beautiful woman, portrait, professional photography, high quality, detailed face, symmetrical features, photorealistic, 8k uhd, soft lighting"

# Create .txt caption file for each image
count = 0
for filename in os.listdir(image_dir):
    if filename.endswith(('.png', '.jpg', '.jpeg', '.webp')):
        base_name = os.path.splitext(filename)[0]
        caption_file = os.path.join(image_dir, f"{base_name}.txt")
        with open(caption_file, 'w') as f:
            f.write(caption_text)
        count += 1

print(f"✅ Created {count} caption files!")
print(f"Caption text: {caption_text[:80]}...")

# Verify
txt_files = [f for f in os.listdir(image_dir) if f.endswith('.txt')]
print(f"\n📝 Caption files created: {len(txt_files)}")

# ============================================================================
# CELL 4: CONFIGURE TRAINING PARAMETERS (Run this fourth)
# ============================================================================

# Luna Vega LoRA Configuration
config = {
    # Model settings
    "pretrained_model": "runwayml/stable-diffusion-v1-5",  # SD 1.5 base
    "v2": False,
    "v_parameterization": False,
    
    # Training data
    "train_data_dir": "/content/luna_training/images",
    "output_dir": "/content/luna_training/output",
    "output_name": "luna_vega_v1",
    
    # Network architecture
    "network_dim": 128,  # Rank - higher = more detail but larger file
    "network_alpha": 64,  # Alpha - typically dim/2
    "network_train_unet_only": False,
    "network_train_text_encoder_only": False,
    
    # Training parameters
    "max_train_epochs": 150,
    "batch_size": 1,
    "gradient_accumulation_steps": 1,
    "learning_rate": "1e-4",
    "lr_scheduler": "cosine_with_restarts",
    "lr_warmup_steps": 15,  # 10% of epochs
    "lr_restart_cycles": 3,
    "optimizer_type": "AdamW8bit",
    
    # Image settings
    "resolution": 1536,
    "enable_bucket": True,
    "min_bucket_reso": 256,
    "max_bucket_reso": 2048,
    "bucket_reso_steps": 64,
    
    # Advanced settings
    "mixed_precision": "fp16",
    "full_fp16": False,
    "fp8_base": False,
    "clip_skip": 2,
    "gradient_checkpointing": True,
    "seed": 42,
    "max_token_length": 75,
    "xformers": True,
    "mem_eff_attn": False,
    "flash_attn": False,
    
    # Saving
    "save_every_n_epochs": 50,
    "save_last_n_epochs": 2,
    "keep_last_n_epochs": 2,
    
    # Logging
    "log_with": "tensorboard",
    "log_tracker_name": "luna_vega_training",
    
    # Caption settings
    "caption_extension": ".txt",
    "shuffle_caption": False,
    "keep_tokens": 0,
    
    # Augmentation (disabled for now)
    "flip_aug": False,
    "color_aug": False,
    "random_crop": False,
    
    # Regularization (not needed for style LoRA)
    "reg_data_dir": None,
    "prior_loss_weight": 1.0,
}

print("🎯 LUNA VEGA LoRA TRAINING CONFIGURATION")
print("=" * 60)
for key, value in config.items():
    print(f"{key:30s}: {value}")
print("=" * 60)
print("\n✅ Configuration set! Ready to train.")

# Calculate estimated training time
num_images = len([f for f in os.listdir(config["train_data_dir"]) if f.endswith(('.png', '.jpg', '.jpeg', '.webp'))])
steps_per_epoch = num_images // config["batch_size"]
total_steps = steps_per_epoch * config["max_train_epochs"]
estimated_hours = total_steps / 3600  # Rough estimate: 1 step ≈ 1 second

print(f"\n⏱️  ESTIMATED TRAINING TIME:")
print(f"   Images: {num_images}")
print(f"   Steps per epoch: {steps_per_epoch}")
print(f"   Total steps: {total_steps}")
print(f"   Estimated time: {estimated_hours:.1f} hours ({estimated_hours*60:.0f} minutes)")

# ============================================================================
# CELL 5: START TRAINING (Run this fifth - THIS IS THE MAIN TRAINING!)
# ============================================================================

import subprocess

print("🚀 STARTING LUNA VEGA LoRA TRAINING!")
print("=" * 60)
print(f"Output name: {config['output_name']}")
print(f"Base model: {config['pretrained_model']}")
print(f"Epochs: {config['max_train_epochs']}")
print(f"Network dim: {config['network_dim']}")
print(f"Learning rate: {config['learning_rate']}")
print("=" * 60)
print("\n⏳ Training will take 1-3 hours...")
print("You can monitor progress in the output below.\n")

# Build command
cmd = [
    "accelerate", "launch", "--num_cpu_threads_per_process=2",
    "train_network.py",
    f"--pretrained_model_name_or_path={config['pretrained_model']}",
    f"--train_data_dir={config['train_data_dir']}",
    f"--output_dir={config['output_dir']}",
    f"--output_name={config['output_name']}",
    f"--max_train_epochs={config['max_train_epochs']}",
    f"--batch_size={config['batch_size']}",
    f"--network_dim={config['network_dim']}",
    f"--network_alpha={config['network_alpha']}",
    f"--learning_rate={config['learning_rate']}",
    f"--lr_scheduler={config['lr_scheduler']}",
    f"--lr_warmup_steps={config['lr_warmup_steps']}",
    f"--lr_restart_cycles={config['lr_restart_cycles']}",
    f"--optimizer_type={config['optimizer_type']}",
    f"--mixed_precision={config['mixed_precision']}",
    f"--save_every_n_epochs={config['save_every_n_epochs']}",
    f"--save_last_n_epochs={config['save_last_n_epochs']}",
    f"--keep_last_n_epochs={config['keep_last_n_epochs']}",
    f"--clip_skip={config['clip_skip']}",
    f"--gradient_checkpointing",
    f"--seed={config['seed']}",
    f"--caption_extension={config['caption_extension']}",
    f"--resolution={config['resolution']}",
    f"--enable_bucket",
    f"--min_bucket_reso={config['min_bucket_reso']}",
    f"--max_bucket_reso={config['max_bucket_reso']}",
    f"--bucket_reso_steps={config['bucket_reso_steps']}",
    f"--log_with={config['log_with']}",
    f"--log_tracker_name={config['log_tracker_name']}",
]

# Add xformers if enabled
if config["xformers"]:
    cmd.append("--xformers")

# Start training
try:
    result = subprocess.run(cmd, check=True, capture_output=False, text=True)
    print("\n" + "=" * 60)
    print("✅ TRAINING COMPLETED SUCCESSFULLY!")
    print("=" * 60)
except subprocess.CalledProcessError as e:
    print("\n" + "=" * 60)
    print("❌ TRAINING FAILED!")
    print(f"Error code: {e.returncode}")
    print("=" * 60)
    raise

# ============================================================================
# CELL 6: DOWNLOAD TRAINED LoRA (Run this after training completes)
# ============================================================================

from google.colab import files
import os

output_file = f"/content/luna_training/output/{config['output_name']}.safetensors"

if os.path.exists(output_file):
    print(f"📥 Downloading trained LoRA: {output_file}")
    print(f"File size: {os.path.getsize(output_file) / (1024*1024):.1f} MB")
    files.download(output_file)
    print("\n✅ Download started!")
    print(f"\n💾 Save location: /home/medy/Documents/apos-agent/models/lora/")
    print("\n🎉 LUNA VEGA LoRA TRAINING COMPLETE!")
else:
    print("❌ Error: Output file not found!")
    print("Check the training output for errors.")
    print(f"Looking for: {output_file}")
    
    # List what's in output directory
    if os.path.exists(config["output_dir"]):
        print(f"\n📁 Contents of output directory:")
        for f in os.listdir(config["output_dir"]):
            print(f"  - {f}")

# ============================================================================
# BONUS CELL: TEST THE LoRA (Optional - run after downloading)
# ============================================================================

"""
To test your LoRA, use these prompts in your favorite SD UI:

Positive prompt:
luna_vega, beautiful woman, portrait, golden hour, professional photography, 85mm lens, f/1.8, bokeh, detailed eyes, symmetrical features, photorealistic, 8k uhd

Negative prompt:
deformed, distorted, disfigured, ugly, blurry, low quality, bad anatomy, extra limbs, missing fingers, mutated hands, poorly drawn face, poorly drawn hands

Settings:
- Steps: 30
- CFG Scale: 7
- Sampler: DPM++ 2M Karras
- Model: Anything v5 or Realistic Vision V6
- LoRA: luna_vega_v1.safetensors at weight 1.0
"""

print("🧪 LUNA VEGA LoRA TEST PROMPTS")
print("=" * 60)
print("\nPositive prompt:")
print("luna_vega, beautiful woman, portrait, golden hour, professional photography, 85mm lens, f/1.8, bokeh, detailed eyes, symmetrical features, photorealistic, 8k uhd")
print("\nNegative prompt:")
print("deformed, distorted, disfigured, ugly, blurry, low quality, bad anatomy, extra limbs, missing fingers, mutated hands, poorly drawn face, poorly drawn hands")
print("\nRecommended settings:")
print("- Steps: 30")
print("- CFG Scale: 7")
print("- Sampler: DPM++ 2M Karras")
print("- LoRA weight: 1.0")
print("=" * 60)
```

---

## 📋 QUICK START GUIDE:

### **Step 1: Open Colab**
- You're already signed in ✅
- Go to: https://colab.research.google.com
- Click "New Notebook"

### **Step 2: Copy Code**
- Copy ALL the code above (entire block)
- Paste into the first cell in Colab
- The code is organized into 6 cells separated by comments

### **Step 3: Run Each Cell**
1. **Cell 1:** Install dependencies (5-10 min)
2. **Cell 2:** Upload 12 images from `/home/medy/Documents/apos-agent/main avatar/`
3. **Cell 3:** Auto-create captions (instant)
4. **Cell 4:** Set configuration (instant)
5. **Cell 5:** START TRAINING (1-3 hours) ⚡
6. **Cell 6:** Download LoRA when done

### **Step 4: Monitor Training**
- Watch the output in Cell 5
- Shows progress, loss, ETA
- Takes 1-3 hours depending on GPU

### **Step 5: Download & Test**
- Cell 6 auto-downloads when training finishes
- Save to: `/home/medy/Documents/apos-agent/models/lora/`
- Test with provided prompts

---

## ⚙️ CONFIGURATION SUMMARY:

| Parameter | Value | Notes |
|-----------|-------|-------|
| Base Model | SD 1.5 | Compatible with Z Image Turbo |
| Epochs | 150 | Good balance of quality/speed |
| Network Dim | 128 | High detail |
| Network Alpha | 64 | Standard (dim/2) |
| Learning Rate | 1e-4 | Optimal for most cases |
| Resolution | 1536 | High quality |
| Batch Size | 1 | Fits in Colab GPU |
| Optimizer | AdamW8bit | Memory efficient |
| Precision | FP16 | Fast training |

---

## 🕐 TIMELINE:

| Step | Time | Status |
|------|------|--------|
| Setup Colab | 2 min | Ready |
| Install deps | 5-10 min | Automated |
| Upload images | 2 min | Manual |
| Create captions | Instant | Automated |
| **Training** | **1-3 hours** | **Main task** |
| Download | 1 min | Automated |
| **TOTAL** | **~2-4 hours** | **Mostly automated** |

---

## 💡 PRO TIPS:

1. **Don't close the browser tab** during training
2. **Colab won't disconnect** if you're actively running code
3. **Check GPU type:** Runtime → Change runtime type → GPU (T4 recommended)
4. **Monitor progress:** Look for "Epoch X/Y" and loss values
5. **If training fails:** Reduce epochs to 100 and try again
6. **Save checkpoints:** Automatically saves every 50 epochs

---

## 🆘 TROUBLESHOOTING:

**Problem:** Out of memory  
**Solution:** Reduce resolution to 1024 or batch_size to 1

**Problem:** Training too slow  
**Solution:** Enable xformers (already enabled in config)

**Problem:** Loss not decreasing  
**Solution:** Increase learning rate to 2e-4

**Problem:** Overfitting  
**Solution:** Reduce epochs to 100 or add dropout

**Problem:** Colab disconnects  
**Solution:** Use paid Colab Pro or Tensor.art instead

---

## 🎯 NEXT STEPS AFTER TRAINING:

Once you have the LoRA file:
1. Test with sample prompts
2. Generate 200+ content images
3. Set up social media accounts
4. Launch Luna Vega brand
5. Start monetizing

**I'll handle all of this once training is complete!**

---

**Ready to start? Copy the code into Colab and run Cell 1!** 🚀
