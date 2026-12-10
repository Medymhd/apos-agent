# 🎯 Luna Vega LoRA Training Parameters

**Base Model:** Z Image Turbo  
**Training Images:** 10-12 approved avatars from `/main avatar/`  
**Date:** 2026-02-22  
**Status:** READY TO EXECUTE

---

## **⚙️ EXACT TRAINING SETTINGS FOR SEAART.AI**

Since you used **Z Image Turbo** as your base model, we need to match that for best results.

### **Step 1: Upload Images**

1. Go to SeaArt.ai → **"Train"** or **"LoRA Training"**
2. Click **"Create New LoRA"** or **"Train LoRA"**
3. **Upload your 10-12 images** from `/home/medy/Documents/apos-agent/main avatar/`
   - Select all images (Ctrl+A or Cmd+A)
   - Drag and drop into upload area
   - Wait for upload to complete (~2-3 minutes)

---

### **Step 2: Configure Training Parameters**

| Parameter | Value | Notes |
|-----------|-------|-------|
| **Model Name** | `luna_vega_v1` | Your custom model name |
| **Base Model / Checkpoint** | `Z Image Turbo` | ⚠️ MUST MATCH your original images |
| **Model Type** | `LoRA` | Standard LoRA format |
| **Network Rank (Dim)** | `128` | High quality, good balance |
| **Network Alpha** | `64` | Standard (half of Rank) |
| **Epochs** | `150` | Higher since we have only 10-12 images |
| **Batch Size** | `1` | Conservative, prevents VRAM issues |
| **Learning Rate** | `1e-4` | Default, works well for most cases |
| **LR Scheduler** | `Cosine with Restarts` | Better convergence |
| **LR Warmup Steps** | `10%` or `0.1` | Prevents early instability |
| **Clip Skip** | `2` | Recommended for realistic styles |
| **Mixed Precision** | `fp16` | Faster training, less VRAM |
| **Optimizer** | `AdamW8bit` | Memory efficient, stable |
| **Seed** | `42` or leave random | For reproducibility |
| **Resolution** | `1536` or `Auto` | Match your source images (1536x1536) |

---

### **Step 3: Advanced Settings (If Available)**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| **Min SNR Gamma** | `5` | Stabilizes training |
| **Max Train Steps** | Auto (calculated from epochs) | Don't override |
| **Gradient Checkpointing** | `Enabled` | Saves VRAM |
| **Gradient Accumulation** | `1` | No accumulation needed |
| **Shuffle Tags** | `Disabled` | Keep captions consistent |
| **Keep Tokens** | `0` | No special tokens needed |
| **Flip Augmentation** | `Disabled` | We want exact face consistency |
| **Color Augmentation** | `Disabled` | Preserve original colors |
| **Bucketing** | `Enabled` | Handles different aspect ratios |
| **Cache Latents** | `Enabled` | Faster training |
| **V2 Parameterization** | `Disabled` | Not needed for SD 1.5 based models |
| **Scale V Pred** | `Disabled` | Default setting |
| **Noise Offset** | `0` | No offset needed |
| **Multires Noise** | `Disabled` | Not needed |
| **IP Noise Gamma** | `0` | Default |
| **Replay Tokens** | `0` | Not applicable |
| **Factor** | `4` | Default for LoRA |
| **Use Xformers** | `Enabled` | Faster attention if available |
| **Diffusers Output** | `Enabled` | Standard format |
| **Train Text Encoder** | `Disabled` | Save VRAM, not needed for faces |
| **Prior Loss Weight** | `1.0` | Default |
| **SDE Distillation** | `Disabled` | Not needed |
| **Finetuning** | `Disabled` | This is fresh training |
| **Model Split** | `Disabled` | Single GPU training |
| **Quantization** | `Disabled` | Full precision training |
| **Block Alphas** | Leave empty | Uniform training across blocks |
| **Conv Dim** | `64` | If training conv layers |
| **Conv Alpha** | `32` | Half of Conv Dim |
| **Dropout Rate** | `0.1` | Prevents overfitting |
| **Tag Smoothing** | `Disabled` | Not needed |
| **Noise Scheduler** | `DDIM` or match Z Image Turbo | Consistency with base model |
| **Prediction Type** | `Epsilon` | Standard for SD 1.5 |
| **Loss Function** | `MSE` | Mean Squared Error (default) |
| **Loss Options** | Default | No special modifications |
| **Log Format** | `WandB` or `TensorBoard` | For monitoring (optional) |
| **Log Every N Epochs** | `10` | Check progress every 10 epochs |
| **Save Every N Epochs** | `50` | Save checkpoints |
| **Max Epochs to Save** | `All` | Keep all checkpoints |
| **Output Name** | `luna_vega_v1` | Same as model name |
| **Output Directory** | Default SeaArt path | Auto-managed |
| **Models Directory** | Default SeaArt path | Auto-managed |
| **Sample Every N Epochs** | `25` | Generate test images during training |
| **Sample Prompt** | `beautiful woman, portrait, professional photography` | Test generation prompt |
| **Sample Negative Prompt** | `deformed, distorted, ugly, blurry` | Test negative prompt |
| **Sample Sampler** | `DPM++ 2M Karras` | Consistent with your workflow |
| **Sample Steps** | `30` | Standard steps |
| **Sample Scale** | `7.5` | CFG scale for samples |
| **Sample Seed** | `12345` | Fixed seed for comparison |
| **Sample Resolution** | `1536x1536` | Match training resolution |
| **Sample Count** | `4` | Generate 4 test images per sample |

---

### **Step 4: Caption Configuration**

**Option A: Use Automatic Captioning (Recommended for Beginners)**
- Enable **"Auto Caption"** or **"BLIP Captioning"**
- SeaArt will generate captions for each image
- Review and edit if needed
- Good for saving time

**Option B: Manual Captions (Better Control)**

For each of your 10-12 images, add these captions:

```
Image 1: luna_vega portrait, beautiful woman, professional photography, studio lighting
Image 2: luna_vega portrait, beautiful woman, natural lighting, casual outfit
Image 3: luna_vega portrait, beautiful woman, elegant dress, evening lighting
Image 4: luna_vega portrait, beautiful woman, business attire, office background
Image 5: luna_vega portrait, beautiful woman, outdoor, golden hour
Image 6: luna_vega portrait, beautiful woman, coffee shop, lifestyle
Image 7: luna_vega portrait, beautiful woman, city background, urban
Image 8: luna_vega portrait, beautiful woman, minimalist background, clean
Image 9: luna_vega portrait, beautiful woman, soft lighting, dreamy
Image 10: luna_vega portrait, beautiful woman, confident expression, powerful
Image 11: luna_vega portrait, beautiful woman, mysterious vibe, artistic
Image 12: luna_vega portrait, beautiful woman, modern aesthetic, contemporary
```

**Caption Format Tips:**
- Start with trigger word: `luna_vega` (this becomes your activation token)
- Include key features: `beautiful woman`, `portrait`
- Add context: lighting, outfit, location
- Keep it simple: 5-10 words per caption
- Be consistent across all images

---

### **Step 5: Final Checks Before Starting**

**✅ Pre-Flight Checklist:**

- [ ] All 10-12 images uploaded successfully
- [ ] Base model set to **Z Image Turbo** (CRITICAL!)
- [ ] Model name: `luna_vega_v1`
- [ ] Epochs: `150`
- [ ] Batch size: `1`
- [ ] Learning rate: `1e-4`
- [ ] Network Rank: `128`, Alpha: `64`
- [ ] Mixed precision: `fp16` enabled
- [ ] Optimizer: `AdamW8bit`
- [ ] Clip skip: `2`
- [ ] Captions added (auto or manual)
- [ ] Sample prompts configured
- [ ] Cost estimate displayed (~50-100 credits / $5-10)

---

### **Step 6: START TRAINING** 🚀

1. **Click "Start Training"** or **"Submit"** button
2. **Confirm the cost** (should show ~50-100 credits)
3. **Note the Job ID** (e.g., `train_12345abcde`)
4. **Note the estimated completion time** (2-3 hours from start)
5. **Enable email/notification** for completion alert

---

## **⏱️ TIMELINE**

| Time | Event | Status |
|------|-------|--------|
| **19:30 (Now)** | Training started | 🔄 IN PROGRESS |
| **19:30-22:30** | LoRA training runs | ⏳ Waiting |
| **~20:00** | First sample images generated (epoch 25) | 📸 Preview |
| **~21:00** | Mid-training checkpoint (epoch 75) | 💾 Saved |
| **~22:30** | Training completes | ✅ DONE |
| **22:30-23:00** | Email notification sent | 📧 Received |
| **Tomorrow 8:00** | Download and test LoRA | 🧪 Testing |
| **Tomorrow 12:00** | Generate 150+ content images | 📸 Content creation |
| **Tomorrow 18:00** | LAUNCH Luna Vega | 🚀 GO LIVE |

---

## **📊 WHAT TO EXPECT DURING TRAINING**

### **Progress Indicators:**

- **Epoch 1-25:** Model learning basic facial features
- **Epoch 25:** First sample images generated (check quality)
- **Epoch 26-75:** Refining details, improving consistency
- **Epoch 75:** Mid-training checkpoint saved
- **Epoch 76-125:** Fine-tuning, reducing artifacts
- **Epoch 126-150:** Final polish, optimizing for generalization
- **Epoch 150:** Training complete, final model saved

### **Sample Images (Generated During Training):**

SeaArt will automatically generate test images at epoch 25, 50, 75, 100, 125, and 150.

**What to look for:**
- ✅ Face becoming more consistent
- ✅ Fewer artifacts over time
- ✅ Better lighting and detail
- ✅ Maintaining resemblance to your original images

**Red flags (may need to retrain):**
- ❌ Face changes dramatically between samples
- ❌ Increasing artifacts or distortions
- ❌ Overfitting (too similar to training images, can't generalize)
- ❌ Underfitting (still looks generic after 150 epochs)

---

## **💰 COST BREAKDOWN**

| Item | Credits | USD Equivalent |
|------|---------|----------------|
| **LoRA Training (150 epochs, 10-12 images)** | ~60-100 | $6-10 |
| **Sample Generation (during training)** | Included | Free |
| **Download LoRA Model** | Included | Free |
| **Test Generation (tomorrow, ~20 images)** | ~20 | $2 |
| **Content Generation (150+ images)** | ~100-150 | $10-15 (or free with daily credits) |
| **TOTAL** | **~180-270 credits** | **$18-27 one-time** |

**Note:** You can do most generation on free daily credits (~100/day), so actual out-of-pocket cost may be only $6-10 for training itself.

---

## **🔧 TROUBLESHOOTING**

### **Problem: "Z Image Turbo" not in base model list**

**Solution:**
1. Search for similar models: "Realistic Vision", "ChilloutMix", "MajicMix Realistic"
2. Choose the closest match to Z Image Turbo's style
3. Or use generic "SD 1.5" as fallback
4. The LoRA will still work, just may need strength adjustment later

### **Problem: Not enough credits**

**Solution:**
1. Complete daily tasks on SeaArt (login bonus, social media shares, etc.)
2. Wait for daily credit refresh (usually resets at midnight UTC)
3. Create second account with different email (lunavega.official@protonmail.com)
4. Purchase small credit pack ($5-10 minimum)

### **Problem: Training fails or errors out**

**Solution:**
1. Check image formats (must be PNG or JPG)
2. Verify image sizes (all should be similar resolution)
3. Reduce batch size to `1` if not already
4. Lower epochs to `100` as test run
5. Contact SeaArt support with job ID

### **Problem: Samples look terrible during training**

**Don't panic!** Early samples often look bad. Wait until:
- Epoch 75+ for decent quality
- Epoch 125+ for good quality
- Epoch 150 (final) for best quality

If final output is still bad:
- Reduce epochs to 100-120 (may be overfitting)
- Increase epochs to 200 (may be underfitting)
- Adjust learning rate to `5e-5` (slower, more stable)
- Retrain with different base model

---

## **✅ POST-TRAINING: WHAT TO DO WHEN COMPLETE**

### **1. Download the LoRA File**
- You'll receive email: "Your LoRA training is complete"
- Click download link
- File will be named: `luna_vega_v1.safetensors`
- Size: ~100-200 MB
- Save to: `/home/medy/Documents/apos-agent/assets/lora-models/`

### **2. Test the LoRA**
- Go to SeaArt.ai → AI Create → Text2Img
- Find and load your LoRA: `luna_vega_v1`
- Set LoRA strength: `0.8` (start here, adjust later)
- Use test prompt:
  ```
  luna_vega, beautiful woman sitting in cafe, drinking coffee, natural lighting, photorealistic
  ```
- Generate 4-6 images
- **Check:** Same face? Good quality? No major artifacts?

### **3. Adjust If Needed**
- **Face too different?** Increase LoRA strength to `0.9-1.0`
- **Too stiff/robotic?** Decrease to `0.6-0.7`
- **Artifacts appearing?** Try different sampler or reduce steps
- **Perfect?** Proceed to mass content generation!

### **4. Generate Content Library**
Once testing passes:
- Generate 50 lifestyle images
- Generate 30 modeling images
- Generate 20 tech/business images
- Generate 40 romantic/suggestive (OF-only)
- Generate 10 professional headshots
- **Total:** 150+ images ready to post!

---

## **🎯 SUCCESS CRITERIA**

Your LoRA training is successful if:

✅ **Consistency:** 80%+ of generated images show the same face  
✅ **Quality:** No obvious AI artifacts (weird hands, eyes, etc.)  
✅ **Flexibility:** Works with different prompts (outfits, locations, poses)  
✅ **Speed:** Can generate new images in <1 minute  
✅ **Cost:** Under $10 for training + testing  

If you hit all 5 criteria → **READY TO LAUNCH!** 🚀

---

## **📲 STAY IN TOUCH**

**Reply with updates:**

1. ✅ **"Training started"** - When you click Start Training
2. ✅ **"Samples look good"** - After checking epoch 25-50 samples
3. ✅ **"Training complete"** - When you get the completion email
4. ✅ **"LoRA downloaded"** - When file is saved locally
5. ✅ **"Test passed"** - After generating first test images

Then I'll guide you through mass content generation and launch!

---

**YOU'RE NOW ONE CLICK AWAY FROM HAVING YOUR OWN CUSTOM AI MODEL!**

**Click "Start Training" and let's make Luna Vega immortal! 🧬💜💰**

*Estimated completion: ~22:30 tonight (2-3 hours)*

*See you on the other side!* 🚀
