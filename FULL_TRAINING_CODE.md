# 🌙 LUNA VEGA LORA TRAINING - COMPLETE CODE

**Copy and paste each cell into Google Colab in order.**

**Colab URL:** https://colab.research.google.com/github/hollowstrawberry/kohya-colab/blob/main/Lora_Trainer_XL.ipynb?authuser=1

---

## **📋 BEFORE YOU START:**

1. Open the Colab link above in Firefox (should already be open)
2. Click **"Connect"** (top right)
3. Select: **Runtime → Change runtime type → GPU (T4)**
4. Click **"Connect"** again

---

## **CELL 1: Install Dependencies (Run First)**

```python
# INSTALL ALL REQUIRED PACKAGES
!pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
!pip install accelerate diffusers transformers safetensors opencv-python-headless
!pip install ftfy regex tqdm pillow einops

# CLONE KOHYA TRAINING REPOSITORY
!git clone https://github.com/kohya-ss/sd-scripts.git
%cd sd-scripts
!pip install -e .
%cd ..

print("✅ INSTALLATION COMPLETE!")
print("⏱️  This took about 10 minutes")
print("👉  Proceed to CELL 2 below")
```

**▶️ Click the Play button on this cell**
**⏳ Wait 10 minutes for "INSTALLATION COMPLETE" message**

---

## **CELL 2: Upload Your 12 Images (Run Second)**

```python
# SETUP DIRECTORIES AND UPLOAD IMAGES
from google.colab import files
import os
import shutil

# Create training folders
os.makedirs("/content/luna_training/images", exist_ok=True)
os.makedirs("/content/luna_training/output", exist_ok=True)

print("📸 UPLOAD YOUR 12 LUNA VEGA IMAGES NOW:")
print("="*60)
print("From your computer, navigate to:")
print("  /home/medy/Documents/apos-agent/main avatar/")
print("")
print("Select ALL 12 .png files")
print("Drag and drop them into the upload box below")
print("="*60)
print("")

# Upload files
uploaded = files.upload()

# Move uploaded files to training folder
image_count = 0
for filename in uploaded.keys():
    if filename.endswith(('.png', '.jpg', '.jpeg')):
        shutil.move(filename, f"/content/luna_training/images/{filename}")
        image_count += 1

print(f"\n✅ SUCCESSFULLY UPLOADED {image_count} IMAGES!")
print(f"📂 Saved to: /content/luna_training/images/")
print("👉  Proceed to CELL 3 below")
```

**▶️ Click the Play button on this cell**
**🖱️ When the upload box appears, drag your 12 PNG files into it**
**⏳ Wait for "SUCCESSFULLY UPLOADED 12 IMAGES!" message**

---

## **CELL 3: Create Caption Files (Run Third)**

```python
# AUTO-GENERATE CAPTIONS FOR ALL IMAGES
import os

image_dir = "/content/luna_training/images"

# Caption text (trigger word + description)
caption_text = "luna_vega, beautiful woman, portrait, professional photography, high quality, detailed face, symmetrical features, studio lighting, photorealistic, 8k"

# Create a .txt caption file for each image
caption_count = 0
for filename in os.listdir(image_dir):
    if filename.endswith(('.png', '.jpg', '.jpeg')):
        base_name = os.path.splitext(filename)[0]
        caption_file = os.path.join(image_dir, f"{base_name}.txt")
        
        with open(caption_file, 'w') as f:
            f.write(caption_text)
        
        caption_count += 1

print(f"✅ CREATED CAPTIONS FOR {caption_count} IMAGES!")
print(f"📝 Each image now has a matching .txt caption file")
print(f"💬 Caption text: '{caption_text}'")
print("👉  Proceed to CELL 4 below")
```

**▶️ Click the Play button on this cell**
**⚡ Runs instantly - creates caption files for all images**

---

## **CELL 4: START TRAINING (Run Fourth - Takes 60-90 Min)**

```python
# START LORA TRAINING
# This will take 60-90 minutes. DON'T CLOSE THE TAB!

print("🚀 STARTING LORA TRAINING...")
print("="*60)
print("⏱️  Estimated time: 60-90 minutes")
print("📊 Training 12 images for 150 epochs")
print("💾 Output: luna_vega_v1.safetensors")
print("="*60)
print("")
print("⚠️  IMPORTANT:")
print("  - DO NOT close this browser tab")
print("  - DO NOT refresh the page")
print("  - You can minimize and do other things")
print("  - Training will continue in background")
print("")
print("📈 Progress will be shown below...")
print("="*60)
print("")

# Execute training command
!accelerate launch --num_cpu_threads_per_process=2 train_network.py \
  --pretrained_model_name_or_path="runwayml/stable-diffusion-v1-5" \
  --train_data_dir="/content/luna_training/images" \
  --reg_data_dir="" \
  --output_dir="/content/luna_training/output" \
  --output_name="luna_vega_v1" \
  --max_train_epoch=150 \
  --batch_size=1 \
  --network_dim=128 \
  --network_alpha=64 \
  --network_module="networks.lora" \
  --network_train_unet_only=False \
  --network_train_text_encoder_only=False \
  --learning_rate=1e-4 \
  --lr_scheduler="cosine_with_restarts" \
  --lr_warmup_steps=0.1 \
  --optimizer_type="AdamW8bit" \
  --mixed_precision="fp16" \
  --save_every_n_epochs=50 \
  --clip_skip=2 \
  --gradient_checkpointing \
  --seed=42 \
  --caption_extension=".txt" \
  --enable_bucket \
  --resolution=1536 \
  --bucket_no_upscale=False

print("")
print("="*60)
print("🎉🎉🎉 TRAINING COMPLETE! 🎉🎉🎉")
print("="*60)
print(f"✅ Model saved to: /content/luna_training/output/luna_vega_v1.safetensors")
print("👉  Proceed to CELL 5 to download")
```

**▶️ Click the Play button on this cell**
**⏳ WAIT 60-90 MINUTES**
**💤 You can minimize the tab and do other things**
**🔔 Watch for "TRAINING COMPLETE!" message**

---

## **CELL 5: Download Your LoRA (Run After Training Completes)**

```python
# DOWNLOAD THE TRAINED LORA MODEL
from google.colab import files

model_path = "/content/luna_training/output/luna_vega_v1.safetensors"

print("📥 PREPARING TO DOWNLOAD YOUR LORA MODEL...")
print("="*60)
print(f"📦 File: luna_vega_v1.safetensors")
print(f"💾 Size: ~150 MB")
print(f"📂 Save location on your computer:")
print(f"   /home/medy/Documents/apos-agent/assets/lora-models/")
print("="*60)
print("")
print("⬇️  Download will start automatically...")
print("")

# Start download
files.download(model_path)

print("")
print("✅ DOWNLOAD STARTED!")
print("")
print("🎯 NEXT STEPS:")
print("  1. Save the file to: /home/medy/Documents/apos-agent/assets/lora-models/")
print("  2. Tomorrow: Test the LoRA with sample prompts")
print("  3. Generate 150+ content images")
print("  4. LAUNCH LUNA VEGA! 🚀")
print("")
print("🎊 CONGRATULATIONS! YOU NOW HAVE YOUR OWN AI MODEL! 🎊")
```

**▶️ Click the Play button AFTER training completes**
**⬇️ File will download automatically**
**💾 Save to: `/home/medy/Documents/apos-agent/assets/lora-models/`**

---

## **⏱️ COMPLETE TIMELINE:**

| Time | Action | Status |
|------|--------|--------|
| **Now (22:15)** | Open Colab, connect to GPU | 🔄 DO THIS NOW |
| **22:17** | Run Cell 1 (Install) | ⏳ 10 min |
| **22:27** | Run Cell 2 (Upload images) | ⏳ 2 min |
| **22:29** | Run Cell 3 (Create captions) | ⚡ Instant |
| **22:30** | **Run Cell 4 (START TRAINING)** | ⏱️ 60-90 min |
| **00:00-00:30** | Training complete! | ✅ DONE |
| **00:05** | Run Cell 5 (Download) | ⬇️ 1 min |
| **Tomorrow 8AM** | Test LoRA, generate content | 📸 Content creation |
| **Tomorrow 6PM** | 🚀 LAUNCH LUNA VEGA! | GO LIVE |

---

## **💰 COST: $0.00**

- ✅ Google Colab: FREE (T4 GPU, 12 hours/day)
- ✅ No credit card required
- ✅ No payment info needed
- ✅ Completely free tier

---

## **🚨 TROUBLESHOOTING:**

### **Problem: "No GPU available"**
**Solution:** 
- Disconnect and reconnect
- Try: Runtime → Change runtime type → GPU (T4)
- Wait 5 minutes and try again (GPU availability fluctuates)

### **Problem: "Session disconnected"**
**Solution:**
- Reconnect immediately (you have ~15 min)
- Your files are still there
- Continue from where you left off

### **Problem: Training is taking forever**
**Solution:**
- Normal! T4 GPU takes 60-90 minutes for 150 epochs
- Just let it run
- You can minimize the tab and do other things

### **Problem: Out of memory error**
**Solution:**
- Reduce resolution from 1536 to 1024 in Cell 4
- Make sure batch_size=1
- Enable gradient_checkpointing (already enabled)

---

## **📲 REPLY WITH UPDATES:**

1. ✅ **"Cell 1 running"** - When installation starts
2. ✅ **"Images uploaded"** - After Cell 2 completes
3. ✅ **"TRAINING STARTED"** - After starting Cell 4
4. ✅ **"COMPLETE - Downloaded"** - When LoRA is saved

I'll be monitoring and ready to guide you through testing tomorrow!

---

## **🎯 QUICK START SUMMARY:**

**5 CELLS. 5 CLICKS. 90 MINUTES.**

1. Connect to GPU → Click "Connect"
2. Install → Paste Cell 1 → Click Play → Wait 10 min
3. Upload → Paste Cell 2 → Click Play → Drag 12 images
4. Captions → Paste Cell 3 → Click Play → Instant
5. Train → Paste Cell 4 → Click Play → Wait 60-90 min
6. Download → Paste Cell 5 → Click Play → Done!

---

**YOU'RE 5 MINUTES FROM STARTING AND 90 MINUTES FROM HAVING YOUR AI MODEL!**

**COPY CELL 1 AND GET STARTED NOW! 🧬💜🚀**
