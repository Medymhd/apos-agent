# Luna Vega LoRA Training - Working Reference

**Status:** ✅ Successfully completed on 2026-02-24  
**Model:** `luna_vega_v1.safetensors` (289 MB)  
**Location:** `/home/medy/Documents/apos-agent/models/lora/luna_vega_v1.safetensors`

---

## What Worked

### Environment
- **Platform:** Google Colab (GPU runtime)
- **Base Model:** runwayml/stable-diffusion-v1-5
- **Kohya-ss:** Latest from GitHub (cloned during script)
- **Python:** Colab default (3.10+)

### Critical Dependencies (Exact Versions)

```bash
# PyTorch (CUDA 12.1)
torch==2.5.1
torchvision==0.20.1
torchaudio==2.5.1

# Core ML libraries
accelerate==0.28.0
peft==0.9.0                    # CRITICAL: newer versions break kohya-ss
transformers==4.39.3
diffusers==0.26.3
safetensors==0.4.2
huggingface_hub==0.21.4

# Optimizer (REQUIRED for AdamW8bit)
bitsandbytes==0.43.3           # CRITICAL: missing this causes import errors

# Supporting libraries
ftfy regex tqdm pillow opencv-python-headless einops albumentations tensorboardX pytorch-lightning==1.9.0 voluptuous open-clip-torch
```

### Training Configuration

**Dataset:**
- 12 images of Luna Vega (portraits, high quality)
- Resolution: 768x768 (bucketed, enable_bucket=true)
- Caption: Single shared caption for all images
- Repeats: 1 per image

**Training Parameters:**
```python
max_train_epochs=150
train_batch_size=1
learning_rate=1e-4
lr_scheduler=cosine_with_restarts
lr_warmup_steps=15
optimizer_type=AdamW8bit        # Requires bitsandbytes
max_grad_norm=1.0
mixed_precision=fp16
clip_skip=2
gradient_checkpointing=True     # Saves VRAM

# LoRA architecture
network_module=networks.lora
network_dim=128
network_alpha=64                # Alpha = dim/2 is standard

# Saving
save_every_n_epochs=50
save_last_n_epochs_state=2
save_model_as=safetensors
```

**Training Stats:**
- Total steps: 1800 (12 images × 1 repeat × 150 epochs)
- Duration: ~76 minutes
- Final average loss: 0.0596
- Output: 289 MB .safetensors file

---

## Directory Structure

```
/content/luna_training/
├── images/
│   └── luna_vega/
│       ├── image_01.png
│       ├── image_01.txt         # Caption file (same name as image)
│       ├── image_02.png
│       ├── image_02.txt
│       └── ...
├── output/
│   └── luna_vega_v1.safetensors
└── logs/                        # TensorBoard logs
```

### Dataset Config TOML

```toml
[[datasets]]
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
  image_dir = "/content/luna_training/images/luna_vega"
  class_tokens = "luna_vega"
  num_repeats = 1
  caption_extension = ".txt"
```

---

## The Working Script

**File:** `LORA_TRAINING_ACTUALLY_WORKING.py`

This is the ONLY script you need. All other training scripts have been deleted.

### Key Fixes That Made It Work

1. **bitsandbytes installed** - Missing dependency for AdamW8bit optimizer
2. **peft==0.9.0** - Newer versions incompatible with kohya-ss
3. **Correct logging_dir** - Required for TensorBoard
4. **Proper accelerate version** - 0.28.0 works, newer ones break
5. **All imports verified** before training starts

### How to Use

1. Open Google Colab → New notebook
2. Set runtime: GPU (T4 or better)
3. Copy entire `LORA_TRAINING_ACTUALLY_WORKING.py` into a cell
4. Run all cells sequentially
5. Upload your 12 images when prompted
6. Wait ~76 minutes for training
7. Download the `.safetensors` file automatically

---

## Using the Trained LoRA

### In Automatic1111 / WebUI

1. Place `luna_vega_v1.safetensors` in:
   ```
   stable-diffusion-webui/models/Lora/
   ```

2. Use in prompt:
   ```
   <lora:luna_vega_v1:0.8>
   ```
   
   Full example:
   ```
   luna_vega, beautiful woman, portrait, <lora:luna_vega_v1:0.8>, professional photography, high quality
   ```

3. Recommended weight: 0.6 - 1.0
   - 0.6: Subtle influence
   - 0.8: Balanced (recommended)
   - 1.0: Full strength

### In ComfyUI

1. Place in:
   ```
   ComfyUI/models/loras/
   ```

2. Add LoRA node between checkpoint and CLIP/text encode

---

## Files Kept

✅ **Scripts:**
- `LORA_TRAINING_ACTUALLY_WORKING.py` - The working training script

✅ **Assets:**
- `kohya sd-scripts-main.zip` - Kohya backup for offline reference
- `models/lora/luna_vega_v1.safetensors` - Trained model

✅ **Documentation:**
- `docs/LORA_TRAINING_REFERENCE.md` - This file

---

## Troubleshooting

### Common Errors Fixed

| Error | Solution |
|-------|----------|
| `ModuleNotFoundError: bitsandbytes` | Install `bitsandbytes==0.43.3` |
| `ImportError: cannot import name 'clear_device_cache'` | Use `accelerate==0.28.0` |
| `peft` version conflicts | Pin to `peft==0.9.0` |
| Training crashes at start | Verify GPU runtime selected in Colab |
| Out of memory | `gradient_checkpointing` already enabled; reduce batch_size if needed |

### Verification Commands

After installation, verify:
```python
import torch
import peft
import accelerate
import bitsandbytes as bnb

print(f"GPU: {torch.cuda.get_device_name(0)}")
print(f"peft: {peft.__version__}")
print(f"accelerate: {accelerate.__version__}")
print(f"bitsandbytes: {bnb.__version__}")
```

All should print without errors.

---

## Next Steps

1. **Test the model** - Generate images with various prompts
2. **Adjust weight** - Try 0.6, 0.8, 1.0 to find sweet spot
3. **Create variations** - Train additional LoRAs with different styles
4. **Monetize** - Offer custom LoRA training as a service

---

**Created:** 2026-02-24  
**By:** APOS (Medy's Digital Clone)  
**Training Time:** 76 minutes  
**Final Loss:** 0.0596 ✅
