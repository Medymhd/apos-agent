# Kaggle Setup Guide - Luna Vega LoRA Training

## Quick Start (5 minutes)

### Step 1: Create Kaggle Account
1. Go to https://www.kaggle.com
2. Sign up with Google account (fastest)
3. Verify phone number (required for GPU access)

### Step 2: Upload Training Images
1. Click **"Datasets"** → **"New Dataset"**
2. Drag & drop your 48 Luna Vega images from `/kaggle/input/datasets/lunavega/lvtrainingdata-zip`
3. Name it: `lunavega` (to match path: `/kaggle/input/datasets/lunavega/lvtrainingdata-zip`)
4. Click **"Create"**

### Step 3: Create Notebook
1. Click **"Code"** → **"New Notebook"**
2. Settings (right panel):
   - **GPU**: Select **P100** (best option available)
   - **Internet**: **On** (required for model download)
   - **Memory**: 16GB RAM (default)
3. Name it: `Luna Vega LoRA Training`

### Step 4: Run the Training Script
1. Copy the entire content of `/home/medy/Documents/apos-agent/scripts/04_Z_IMAGE_TURBO_LORA_TRAINING_V2.py`
2. Paste into a new Kaggle notebook cell
3. The `TRAIN_INPUT` path is already set correctly:
   ```python
   TRAIN_INPUT = "/kaggle/input/datasets/lunavega/lvtrainingdata-zip"
   ```
4. Click **"Run All"** or run cell by cell

### Step 5: Download Results
After training completes (~2-4 hours):
1. Click **"Output"** tab on the right
2. Download `luna_vega_final.safetensors` (~50-100 MB)
3. Save to: `/home/medy/Documents/apos-agent/models/lora/`

---

## Kaggle Limits (Free Tier)

| Resource | Limit | Notes |
|----------|-------|-------|
| **GPU Time** | 30 hours/week | Resets weekly |
| **Session** | 12 hours max | Auto-saves output |
| **RAM** | 16GB | Enough for Z-Image |
| **Disk** | 50GB+ | Enough for model + output |
| **Datasets** | 100GB total | Upload your images once |

---

## Troubleshooting

### "No GPU available"
- Phone verification required
- Wait a few hours after verification
- Try P100 instead of A100

### "Out of memory"
- Notebook already optimized for 16GB
- Close other browser tabs
- Try restarting the session

### "Dataset not found"
- Check dataset is **Public** or **Private** (not hidden)
- Match the path exactly: `/kaggle/input/<dataset-name>`
- Dataset name is case-sensitive

---

## Kaggle GPU Options (Your Account)

| GPU | VRAM | Performance | Recommendation |
|-----|------|-------------|----------------|
| **P100** | 16GB | Good | ✅ Best single GPU |
| **T4 x2** | 16GB (8GB each) | Moderate | ⚠️ Dual GPU, may need code changes |
| **TPU v5e-8** | N/A | Fast | ⚠️ Requires TPU-specific code |

**Use P100** - already optimized for it in the script.

---

## Cost Comparison

| Platform | GPU | Cost/Hour | Training Cost |
|----------|-----|-----------|---------------|
| **Kaggle** | P100 16GB | **FREE** | $0 |
| **Colab Pro** | A100 40GB | ~$0.50 | ~$1-2 |
| **RunPod** | A100 40GB | $0.39 | ~$0.80 |
| **Your GPU** | 16GB | - | ❌ Won't fit |

---

## Next Steps After Download

1. **Test the LoRA:**
   ```python
   # Use with Z-Image-Turbo pipeline
   pipe.load_lora_weights("luna_vega_final.safetensors")
   image = pipe(prompt="luna_vega, portrait").images[0]
   ```

2. **Share on Civitai/HuggingFace** (optional)

3. **Retrain with more images** if needed

---

## Files

- **Training Script:** `/home/medy/Documents/apos-agent/scripts/04_Z_IMAGE_TURBO_LORA_TRAINING_V2.py`
- **Setup Guide:** `/home/medy/Documents/apos-agent/docs/KAGGLE_SETUP.md`
- **Memory:** `/home/medy/Documents/apos-agent/memory/2026-03-01.md`
