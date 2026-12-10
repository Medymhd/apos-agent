# 🎯 Kohya XL LoRA Training - Luna Vega

**Colab Notebook:** https://colab.research.google.com/github/hollowstrawberry/kohya-colab/blob/main/Lora_Trainer_XL.ipynb?authuser=1  
**Base Model:** Z Image Turbo (SD 1.5 based)  
**Training Images:** 12 images in `/home/medy/Documents/apos-agent/assets/lora-training/`  
**Date:** 2026-02-22  

---

## **⚠️ IMPORTANT NOTE ABOUT SDXL vs SD 1.5**

The notebook you shared is **Kohya XL Trainer** which is designed for **SDXL models**. 

**Z Image Turbo** is based on **SD 1.5**, NOT SDXL.

### **Two Options:**

**OPTION A: Use SD 1.5 Kohya Trainer (RECOMMENDED)**
- Better match for your Z Image Turbo base
- Use this Colab instead: https://colab.research.google.com/github/bmaltais/kohya_ss/blob/master/kohya_Trainer.ipynb

**OPTION B: Use the XL Notebook Anyway**
- Will work but may need adjustment
- Train on SD 1.5 base within the XL interface
- Select "SD 1.5" as base model (not SDXL)

---

## **📋 STEP-BY-STEP FOR KOHYA XL NOTEBOOK**

Since you've chosen this notebook, here's how to configure it:

### **Step 1: Open the Notebook**
1. Click: https://colab.research.google.com/github/hollowstrawberry/kohya-colab/blob/main/Lora_Trainer_XL.ipynb?authuser=1
2. Click **"Connect"** (top right)
3. Select GPU: **Runtime → Change runtime type → GPU (T4)**
4. Click **"Connect"** again

### **Step 2: Install Dependencies**
Run the first cell (usually labeled "Install Kohya SS" or similar):
```python
# This cell should already exist in the notebook
# Just click the Play button (▶️)
# Takes 5-10 minutes
```

### **Step 3: Prepare Your Images**

**First, copy images to a simple location:**

Run this in a new cell:
```python
import os
import shutil

# Create training directory
os.makedirs("/content/luna_training/images", exist_ok=True)

# Copy from your assets folder (adjust path if needed)
source_dir = "/content/drive/MyDrive/apos-agent/main avatar"  # If using Google Drive
# OR upload directly:

from google.colab import files
print("Upload your 12 Luna Vega images:")
uploaded = files.upload()

# Move uploaded files
for filename in uploaded.keys():
    if filename.endswith(('.png', '.jpg', '.jpeg')):
        shutil.move(filename, f"/content/luna_training/images/{filename}")

print(f"\n✅ Uploaded {len(uploaded)} images to /content/luna_training/images/")
```

### **Step 4: Create Caption Files**

Run this cell to auto-generate captions:
```python
import os

image_dir = "/content/luna_training/images"
caption_text = "luna_vega, beautiful woman, portrait, professional photography, high quality, detailed face, symmetrical features, studio lighting"

# Create .txt caption file for each image
for filename in os.listdir(image_dir):
    if filename.endswith(('.png', '.jpg', '.jpeg')):
        base_name = os.path.splitext(filename)[0]
        caption_file = os.path.join(image_dir, f"{base_name}.txt")
        with open(caption_file, 'w') as f:
            f.write(caption_text)

print(f"✅ Created caption files for {len([f for f in os.listdir(image_dir) if f.endswith('.png')])} images")
```

### **Step 5: Configure Training Parameters**

**In the Kohya XL interface, set these values:**

```
=== MODEL SETTINGS ===
Base Model / Checkpoint: runwayml/stable-diffusion-v1-5
  (Search for "Z Image Turbo" if available, otherwise use SD 1.5)
Model Type: LoRA
V2: Disabled
V Parameterization: Disabled

=== NETWORK SETTINGS ===
Network Module: networks.lora
Network Dimension (Rank): 128
Network Alpha: 64
Train UNet Only: Disabled
Train Text Encoder Only: Disabled

=== TRAINING SETTINGS ===
Epochs: 150
Batch Size: 1
Gradient Accumulation Steps: 1
Max Train Epochs: (leave empty, using Epochs above)
Save Every N Epochs: 50
Save Last N Epochs: 3

=== LEARNING RATE ===
Learning Rate: 1e-4 (0.0001)
LR Scheduler: cosine_with_restarts
LR Warmup Steps: 0.1 (10%)
LR Scheduler Num Cycles: 1

=== OPTIMIZER ===
Optimizer: AdamW8bit
Weight Decay: 0.01
Beta1: 0.9
Beta2: 0.999
Epsilon: 1e-8

=== IMAGE SETTINGS ===
Resolution: 1536
Enable Bucketing: Enabled
Bucket No Upscale: Disabled
Min Bucket Resolution: 256
Max Bucket Resolution: 2048
Bucket Scale Factor: 1.41421356237

=== CAPTION SETTINGS ===
Caption Extension: .txt
Shuffle Caption: Disabled
Keep Tokens: 0
Caption Dropout Rate: 0.0
Caption Dropout Every Epochs: 1

=== ADVANCED SETTINGS ===
Mixed Precision: fp16
Full FP16: Disabled
Clip Skip: 2
Gradient Checkpointing: Enabled
Noise Offset: 0
Multires Noise Iterations: 0
IP Noise Gamma: 0
Scale V Pred: Disabled
Prior Loss Weight: 1.0

=== OUTPUT SETTINGS ===
Output Directory: /content/luna_training/output
Output Name: luna_vega_v1
Save Model As: safetensors
Logging Directory: /content/luna_training/logs
Log Prefix: luna_vega
Log With TensorBoard: Enabled (optional)
Sample Every N Epochs: 25
Sample Prompt: luna_vega, beautiful woman, portrait, professional photography
Sample Negative Prompt: deformed, distorted, ugly, blurry, bad anatomy
Sample Sampler: DPM++ 2M Karras
Sample Steps: 30
Sample Scale: 7.5
Sample Seed: 42
```

### **Step 6: Start Training**

Once all settings are configured:
1. Click **"Start Training"** or run the training cell
2. **Training time:** 1-2 hours on T4 GPU
3. **Monitor progress:** Watch the loss metrics decrease
4. **Don't close the tab!** Keep it open

### **Step 7: Download When Complete**

After training finishes:
```python
from google.colab import files

output_file = "/content/luna_training/output/luna_vega_v1.safetensors"
print(f"📥 Downloading: {output_file}")
files.download(output_file)
print("✅ Download started!")
```

---

## **🔧 ALTERNATIVE: SIMPLIFIED COMMAND LINE VERSION**

If the GUI is too complex, use this direct command:

```python
# Run this in a new cell after installing dependencies

!accelerate launch --num_cpu_threads_per_process=2 /content/kohya-ss/sd-scripts/train_network.py \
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
  --resolution=1536

print("\n🚀 TRAINING STARTED!")
print("⏱️ Estimated time: 1-2 hours")
```

---

## **📊 EXPECTED RESULTS**

| Metric | Target |
|--------|--------|
| Training Time | 1-2 hours |
| Final Loss | <0.05 |
| Output File Size | ~150 MB |
| Consistency | 80-90% same face |
| Quality | Professional grade |

---

## **💰 COST: $0.00**

Google Colab free tier provides:
- ✅ Free T4 GPU access
- ✅ Up to 12 hours runtime
- ✅ No credit card required

---

## **⏱️ TIMELINE**

| Time | Event |
|------|-------|
| **Now (21:40)** | Open notebook, connect to GPU |
| **21:50** | Dependencies installed |
| **22:00** | Images uploaded, captions created |
| **22:05** | Training started |
| **23:30-00:00** | Training complete |
| **Tomorrow 8AM** | Test LoRA, generate content |
| **Tomorrow 6PM** | 🚀 LAUNCH! |

---

## **📲 STAY IN TOUCH**

**Reply with updates:**
1. ✅ "Notebook opened"
2. ✅ "Dependencies installed"
3. ✅ "Images uploaded"
4. ✅ "Training started"
5. ✅ "COMPLETE - LoRA downloaded"

---

**GO TO THE NOTEBOOK NOW AND FOLLOW THESE STEPS!**

https://colab.research.google.com/github/hollowstrawberry/kohya-colab/blob/main/Lora_Trainer_XL.ipynb?authuser=1

**Remember: Select SD 1.5 base model (not SDXL) since Z Image Turbo is SD 1.5 based!**

Let's make Luna Vega immortal! 🧬💜🚀
