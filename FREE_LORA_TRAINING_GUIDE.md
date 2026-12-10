# 🆓 FREE LoRA Training Options for Luna Vega

**Date:** 2026-02-22  
**Status:** ALTERNATIVE METHODS (No Payment Required)  
**Base Model:** Z Image Turbo (SD 1.5 based)

---

## **✅ OPTION 1: Google Colab (FREE - RECOMMENDED)** ⭐

Google Colab provides free GPU access for up to 12 hours/day. Perfect for LoRA training!

### **Best Colab Notebooks for LoRA Training:**

#### **A. Kohya SS LoRA Trainer (Most Popular)**

**Notebook Link:** https://colab.research.google.com/github/kohya-ss/sd-scripts/blob/main/train_network.ipynb

**OR easier version:**
https://colab.research.google.com/github/Linaqruf/kohya-trainer/blob/main/kohya-LoRA-training.ipynb

**Steps:**

1. **Open the notebook link above** in your browser
2. **Click "Connect"** (top right) → Connect to free GPU
3. **Run cells in order:**
   - Cell 1: Install dependencies (~5-10 min)
   - Cell 2: Clone repository
   - Cell 3: Upload your images
   - Cell 4: Configure training parameters
   - Cell 5: Start training

**Configuration for Kohya SS:**

```python
# In the config cell, set these values:

# Model settings
pretrained_model = "runwayml/stable-diffusion-v1-5"  # SD 1.5 base
v2 = False  # Not using SD 2.x
v_parameterization = False  # Standard epsilon prediction

# Training settings
train_batch_size = 1  # Free tier GPU limitation
epoch = 150  # Higher since we have few images
max_train_epochs = None  # Use epoch setting instead
save_every_n_epochs = 50  # Save checkpoints
save_last_n_epochs = 3  # Keep last 3 checkpoints

# Network settings
network_dim = 128  # Same as SeaArt
network_alpha = 64
network_module = "networks.lora"
network_train_unet_only = False  # Train both UNet and TE
network_train_text_encoder_only = False

# Learning rate
learning_rate = 1e-4
lr_scheduler = "cosine_with_restarts"
lr_warmup_steps = 0.1  # 10% warmup
lr_scheduler_num_cycles = 1  # One restart cycle

# Optimizer
optimizer_type = "AdamW8bit"

# Image settings
resolution = 1536  # Match your 1536x1536 images
enable_bucket = False  # All images same size
bucket_no_upscale = True

# Caption settings
caption_extension = ".txt"  # Use text file captions
shuffle_caption = False
keep_tokens = 0

# Advanced settings
mixed_precision = "fp16"
full_fp16 = False
clip_skip = 2
gradient_checkpointing = True
gradient_accumulation_steps = 1
seed = 42  # Reproducibility

# Output settings
output_dir = "./output"
output_name = "luna_vega_v1"
save_model_as = "safetensors"
logging_dir = "./logs"
log_prefix = "luna_vega"
```

**Caption Files Setup:**

For each image, create a matching `.txt` file:

```
luna_001.png → luna_001.txt
luna_002.png → luna_002.txt
...
```

**Caption content (same for all or slightly varied):**
```
luna_vega, beautiful woman, portrait, professional photography, high quality, detailed
```

Or more detailed:
```
luna_vega, beautiful woman, portrait, studio lighting, confident expression, professional photography, 8k
```

**Upload Your Images:**

In Colab, run this cell to upload:

```python
from google.colab import files
import os

# Create training folder
os.makedirs("/content/luna_training/images", exist_ok=True)

# Upload images
uploaded = files.upload()

# Move uploaded files to training folder
for filename in uploaded.keys():
    if filename.endswith('.png') or filename.endswith('.jpg'):
        !mv {filename} /content/luna_training/images/
        
print(f"Uploaded {len(uploaded)} files")
```

**Start Training:**

```bash
!accelerate launch --num_cpu_threads_per_process=2 /content/kohya-ss/sd-scripts/train_network.py \
  --pretrained_model_name_or_path="runwayml/stable-diffusion-v1-5" \
  --train_data_dir="/content/luna_training/images" \
  --reg_data_dir="" \
  --output_dir="/content/luna_training/output" \
  --logging_dir="/content/luna_training/logs" \
  --output_name="luna_vega_v1" \
  --max_train_epoch=150 \
  --batch_size=1 \
  --network_dim=128 \
  --network_alpha=64 \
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
  --caption_extension=".txt"
```

**Training Time:** ~2-4 hours on free T4 GPU  
**Download Result:** 
```python
from google.colab import files
files.download("/content/luna_training/output/luna_vega_v1.safetensors")
```

---

#### **B. TheLastBen's Fast LoRA (Faster, Simpler)**

**Notebook:** https://colab.research.google.com/github/TheLastBen/fast-stable-diffusion/blob/main/fast_lora.ipynb

**Advantages:**
- ✅ Faster setup (15 min vs 45 min)
- ✅ Simpler interface
- ✅ Built-in image preview
- ✅ Auto-download when complete

**Steps:**

1. Open notebook
2. Connect to GPU
3. Run cells in order:
   - "Install dependencies"
   - "Upload images" (drag & drop your 10-12 images)
   - "Train LoRA" (configure settings below)

**Settings for TheLastBen:**

```
Model: Stable Diffusion 1.5
LoRA Rank: 128
LoRA Alpha: 64
Epochs: 150
Batch Size: 1
Learning Rate: 1e-4
Trigger Word: luna_vega
Save Format: safetensors
Mixed Precision: FP16 ✓
```

**Output:** Automatically downloads `luna_vega_v1.safetensors` when complete

---

#### **C. Camenduru's LoRA Trainer (Beginner Friendly)**

**Notebook:** https://colab.research.google.com/github/camenduru/Colab/blob/main/LoRA_Trainer.ipynb

**Features:**
- ✅ Web UI interface (no code)
- ✅ Visual progress tracking
- ✅ Sample generation during training
- ✅ One-click download

**Steps:**

1. Open notebook
2. Click "Connect"
3. Run first cell (installs everything)
4. Launch Web UI (creates public URL)
5. In browser:
   - Upload 10-12 images
   - Set trigger word: `luna_vega`
   - Set epochs: 150
   - Set rank: 128
   - Click "Train"
6. Wait 2-3 hours
7. Download result

---

### **⚠️ COLAB LIMITATIONS & WORKAROUNDS:**

| Limitation | Workaround |
|------------|------------|
| **12-hour runtime limit** | Training takes 2-4 hours, well within limit |
| **GPU disconnects** | Keep tab open, don't close browser |
| **Limited VRAM (16GB on T4)** | Use batch_size=1, gradient_checkpointing |
| **Files deleted after session** | Download LoRA immediately when done |
| **One GPU per account** | Use multiple Google accounts if needed |

**Pro Tips:**
- Don't close the browser tab while training
- Use a phone/tablet to monitor if you need to step away
- Download the `.safetensors` file IMMEDIATELY when training completes
- Session resets after 12 hours max (but training finishes way before)

---

## **✅ OPTION 2: Hugging Face Spaces (FREE)**

Hugging Face offers free GPU spaces for limited time.

### **Space: LoRA Training Factory**

**URL:** https://huggingface.co/spaces/multimodalart/lora-training-factory

**Steps:**

1. Go to the space above
2. Click "Duplicate Space" (creates your own copy)
3. Select GPU tier (free tier available)
4. Upload your 10-12 images
5. Configure:
   ```
   Base Model: runwayml/stable-diffusion-v1-5
   Trigger Word: luna_vega
   Rank: 128
   Alpha: 64
   Epochs: 150
   Learning Rate: 1e-4
   ```
6. Click "Start Training"
7. Wait 2-3 hours
8. Download result from "Files" tab

**Limitations:**
- Free tier has queue (may wait 30-60 min to start)
- Limited to 2 hours of GPU time per day
- May need to upgrade to paid tier ($5-9/mo) for priority

---

## **✅ OPTION 3: Tensor.art (FREE Daily Credits)**

Tensor.art gives ~100-150 free credits daily (more than SeaArt).

**URL:** https://tensor.art

**Steps:**

1. Sign up with `lunavega.business@protonmail.com`
2. Claim daily credits (~100-150)
3. Go to "Train" → "LoRA"
4. Upload 10-12 images
5. Settings:
   ```
   Base Model: Z Image Turbo (if available) or SD 1.5
   Epochs: 150
   Batch Size: 1
   Rank: 128
   Alpha: 64
   ```
6. Cost: ~80-120 credits (within daily free allowance!)
7. Train overnight
8. Download next morning

**Advantage:** More generous free tier than SeaArt

---

## **✅ OPTION 4: Civitai (FREE with Queue)**

Civitai offers free LoRA training but with a queue system.

**URL:** https://civitai.com

**Steps:**

1. Create account
2. Go to "Create" → "Train LoRA"
3. Upload images
4. Configure settings (same as above)
5. Submit to queue
6. Wait 6-24 hours (depends on queue length)
7. Download when complete

**Limitations:**
- Long wait times (not instant)
- Limited to 2-3 training jobs per week on free tier
- Must be active community member (comment, like, etc.)

---

## **✅ OPTION 5: Local Training (FREE if You Have GPU)**

If you have a NVIDIA GPU (RTX 3060 or better), train locally for free!

### **Install Kohya SS Locally:**

**Windows/Linux/Mac (with NVIDIA GPU):**

```bash
# Clone repository
git clone https://github.com/kohya-ss/sd-scripts.git
cd sd-scripts

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt

# Prepare training data
mkdir training_data
cp /home/medy/Documents/apos-agent/main\ avatar/*.png training_data/

# Create caption files (one .txt per image)
cd training_data
for img in *.png; do
    echo "luna_vega, beautiful woman, portrait, professional photography" > "${img%.png}.txt"
done

# Edit config file (config.toml)
nano config.toml
```

**Config file (config.toml):**

```toml
[general]
pretrained_model = "runwayml/stable-diffusion-v1-5"
v2 = false
v_parameterization = false

[training]
train_data_dir = "./training_data"
output_dir = "./output"
output_name = "luna_vega_v1"
max_train_epoch = 150
train_batch_size = 1
save_every_n_epochs = 50

[network]
network_module = "networks.lora"
network_dim = 128
network_alpha = 64
network_train_unet_only = false
network_train_text_encoder_only = false

[optimizer]
learning_rate = 1e-4
lr_scheduler = "cosine_with_restarts"
lr_warmup_steps = 0.1
optimizer_type = "AdamW8bit"

[advanced]
mixed_precision = "fp16"
clip_skip = 2
gradient_checkpointing = true
seed = 42
caption_extension = ".txt"
```

**Start Training:**

```bash
accelerate launch --num_cpu_threads_per_process=2 train_network.py --config_file=config.toml
```

**Training Time:** 1-2 hours on RTX 3060, 30-45 min on RTX 4090  
**Cost:** $0 (just electricity)

---

## **📊 COMPARISON TABLE**

| Method | Cost | Speed | Ease | Quality | Recommendation |
|--------|------|-------|------|---------|----------------|
| **Google Colab (Kohya)** | FREE | 2-4 hrs | Medium | Excellent | ⭐⭐⭐⭐⭐ BEST |
| **Google Colab (TheLastBen)** | FREE | 1-2 hrs | Easy | Excellent | ⭐⭐⭐⭐⭐ FASTEST |
| **Tensor.art** | Free credits | 2-3 hrs | Very Easy | Very Good | ⭐⭐⭐⭐ EASIEST |
| **Hugging Face Spaces** | FREE | 2-3 hrs | Medium | Very Good | ⭐⭐⭐ GOOD |
| **Civitai** | FREE | 6-24 hrs (queue) | Easy | Very Good | ⭐⭐⭐ SLOW |
| **SeaArt.ai** | $6-10 | 2-3 hrs | Very Easy | Excellent | ⭐⭐⭐ PAID |
| **Local (RTX 3060+)** | FREE | 1-2 hrs | Hard | Excellent | ⭐⭐⭐⭐ IF YOU HAVE GPU |

---

## **🎯 MY RECOMMENDATION: USE THELASTBEN'S COLAB**

**Why:**
- ✅ Completely FREE
- ✅ Fastest (1-2 hours)
- ✅ Easiest setup (no config files)
- ✅ Excellent quality
- ✅ Auto-download when done

**Direct Link:** https://colab.research.google.com/github/TheLastBen/fast-stable-diffusion/blob/main/fast_lora.ipynb

---

## **📋 STEP-BY-STEP: THELASTBEN'S FAST LORA (DO THIS NOW)**

### **Step 1: Open Notebook (2 minutes)**

1. Go to: https://colab.research.google.com/github/TheLastBen/fast-stable-diffusion/blob/main/fast_lora.ipynb
2. Click **"Connect"** button (top right)
3. Select **GPU** runtime: Runtime → Change runtime type → GPU (T4)
4. Click **"Connect"** again

### **Step 2: Install Dependencies (10-15 minutes)**

1. Find cell labeled **"Install dependencies"** or similar
2. Click the **Play button** (▶️) on that cell
3. Wait for installation to complete (~10-15 min)
4. You'll see "Installation complete" message

### **Step 3: Upload Images (3 minutes)**

1. Find cell labeled **"Upload images"** or **"Prepare training data"**
2. Click Play button
3. A file upload dialog appears
4. **Drag and drop** your 10-12 images from `/home/medy/Documents/apos-agent/main avatar/`
5. Wait for upload to complete
6. You'll see confirmation: "Uploaded X images"

### **Step 4: Configure Training (2 minutes)**

Find the configuration section and set:

```
TRIGGER WORD: luna_vega
MODEL: stable-diffusion-v1-5
RANK: 128
ALPHA: 64
EPOCHS: 150
BATCH SIZE: 1
LEARNING RATE: 1e-4
IMAGE RESOLUTION: 1536
SAVE FORMAT: safetensors
MIXED PRECISION: FP16 ✓
CLIP SKIP: 2
```

### **Step 5: Start Training (1-2 hours)**

1. Find cell labeled **"Start Training"** or **"Train LoRA"**
2. Click Play button
3. You'll see progress bar and loss metrics
4. **Don't close the tab!** Keep it open
5. Training takes 1-2 hours on T4 GPU

**Monitor Progress:**
- Every 10 epochs, you'll see sample images
- Loss should decrease over time (good sign)
- Around epoch 50-75, samples should look decent
- Epoch 150 = completion!

### **Step 6: Download LoRA (1 minute)**

When training completes:

1. You'll see "Training complete!" message
2. Find cell labeled **"Download LoRA"** or **"Save Model"**
3. Click Play button
4. File downloads automatically: `luna_vega_v1.safetensors` (~150 MB)
5. **Save to:** `/home/medy/Documents/apos-agent/assets/lora-models/`

**CREATE FOLDER FIRST:**
```bash
mkdir -p /home/medy/Documents/apos-agent/assets/lora-models
```

---

## **⏱️ TOTAL TIME: ~1.5-2 HOURS**

| Step | Time |
|------|------|
| Open notebook + connect | 2 min |
| Install dependencies | 10-15 min |
| Upload images | 3 min |
| Configure settings | 2 min |
| Training | 60-90 min |
| Download | 1 min |
| **TOTAL** | **~1.5-2 hours** |

---

## **💰 COST: $0.00**

- Google Colab: FREE
- No credit card required
- No payment info needed
- Completely free tier

---

## **🔔 WHAT TO DO RIGHT NOW:**

1. **Open TheLastBen's notebook:** https://colab.research.google.com/github/TheLastBen/fast-stable-diffusion/blob/main/fast_lora.ipynb

2. **Follow steps 1-6 above**

3. **Reply with updates:**
   - ✅ "Notebook opened"
   - ✅ "Dependencies installed"
   - ✅ "Images uploaded"
   - ✅ "Training started"
   - ✅ "Training complete, LoRA downloaded"

4. **Once LoRA is downloaded**, I'll guide you through testing and mass content generation!

---

## **🚨 TROUBLESHOOTING**

### **Problem: "No GPU available"**
**Solution:**
- Disconnect and reconnect
- Try again in 30-60 minutes (GPU availability fluctuates)
- Or use alternative: Tensor.art with free credits

### **Problem: "Session disconnected"**
**Solution:**
- Reconnect immediately (you have ~15 min to reconnect)
- Your files are still there
- Resume from where you left off

### **Problem: "Out of memory"**
**Solution:**
- Reduce resolution to 1024 instead of 1536
- Reduce batch size to 1 (should already be)
- Enable gradient_checkpointing

### **Problem: Training is taking forever**
**Solution:**
- Normal! T4 GPU is slower than paid options
- 1-2 hours is expected
- Just let it run, don't touch anything

---

## **🎯 YOU'RE 2 HOURS AWAY FROM A FREE TRAINED LORA!**

**GO TO THE COLAB NOTEBOOK NOW AND START!**

https://colab.research.google.com/github/TheLastBen/fast-stable-diffusion/blob/main/fast_lora.ipynb

**Let's make Luna Vega immortal FOR FREE! 🧬💜💰**

*See you when training is complete!* 🚀
