# 🧬 Luna Vega LoRA Training Configuration

**Last Updated:** 2026-02-23 12:15 PM  
**Status:** Ready to configure in Colab

---

## ⚙️ **Critical Settings**

### **Model Configuration**
- **Base Model:** `Z Turbo` (SD XL variant)
- **Model File:** `sd_xl_base_1.0.safetensors` (or Z Turbo variant)
- **Sampling Algorithm:** `DPM++ 2M Karras`
- **V2 Parameter:** Enabled (for SD XL)

### **Training Parameters**

| Setting | Value | Notes |
|---------|-------|-------|
| **Project Name** | `Luna_Vega` | Your LoRA will be named this |
| **Training Images** | 12 images | In `/home/medy/Documents/apos-agent/main avatar/` |
| **Repeats** | 10-15 | Total steps = images × repeats |
| **Batch Size** | 1-2 | Depends on GPU memory |
| **Epochs** | 10-15 | Adjust based on results |
| **Learning Rate** | 1e-4 | Standard for SD XL |
| **Dim (Network)** | 128 | Good balance for SD XL |
| **Alpha** | 64 | Half of dim (standard ratio) |
| **Optimizer** | AdamW8bit | Memory efficient |
| **LR Scheduler** | cosine_with_restarts | Smooth convergence |
| **LR Warmup** | 5% | Recommended |
| **Max Train Steps** | ~1600 | 12 images × 10 repeats × ~13 epochs |
| **Save Every N Epochs** | 1 | Keep all checkpoints |
| **Clip Skip** | 2 | Standard for SD XL |
| **Mixed Precision** | fp16 | Faster training |
| **Attention** | xformers or sdpa | Both work well |

### **Advanced Settings**

| Setting | Value | Purpose |
|---------|-------|---------|
| **Min SNR Gamma** | 5 | Adjusts loss over time |
| **IP Noise Gamma** | 0.1 | Random noise adjustment |
| **Multi Noise** | Disabled | Unless color balance issues |
| **Cache Latents** | Enabled | Saves memory |
| **Cache Text Encoder Outputs** | Enabled | Faster training |
| **Gradient Checkpointing** | Enabled | Memory efficiency |
| **Gradient Accumulation** | 1 | No accumulation needed |
| **Seed** | Random or fixed | For reproducibility |

---

## 📝 **Colab Configuration Steps**

### **Cell 3: Start Here**

Fill in these values:

```python
# Project settings
project_name = "Luna_Vega"
model_type = "sd_xl_base_1.0.safetensors"  # Z Turbo variant
sampling_algorithm = "DPM++ 2M Karras"

# Dataset settings
image_folder = "/content/drive/MyDrive/Lunas/Luna_Vega/dataset"
repeats = 10  # Adjust based on dataset size

# Training settings
batch_size = 1  # Start with 1, increase if GPU allows
epochs = 15
learning_rate = 1e-4
dim = 128
alpha = 64

# Optimizer settings
optimizer = "AdamW8bit"
lr_scheduler = "cosine_with_restarts"
lr_warmup = 0.05  # 5%

# Advanced
min_snr_gamma = 5
ip_noise_gamma = 0.1
cache_latents = True
cache_text_encoder_outputs = True
gradient_checkpointing = True
mixed_precision = "fp16"
attention = "xformers"  # or "sdpa"

# Output settings
save_every_n_epochs = 1
keep_only_last_n_epochs = None  # Keep all
clip_skip = 2
```

---

## 🚀 **Execution Order**

1. ✅ **Runtime → Connect to GPU** (Already connected: T4)
2. ⏳ **Run Cell 3** (Start Here - configuration)
3. ⏳ **Run Cell 4** (Install dependencies)
4. ⏳ **Run Cell 5** (Login to Hugging Face - if needed)
5. ⏳ **Run Cell 6** (Upload dataset or mount Google Drive)
6. ⏳ **Run Cell 7** (Process dataset - captioning)
7. ⏳ **Run Cell 8** (Start training)
8. ⏳ **Wait 2-3 hours** (Training completes)
9. ⏳ **Download LoRA** (From Google Drive)

---

## 📊 **Expected Results**

### **Training Time**
- **T4 GPU:** 2-3 hours
- **A100 GPU:** 30-45 minutes (Colab Pro)

### **Output Files**
- `Luna_Vega.safetensors` (final LoRA)
- `Luna_Vega_epoch_1.safetensors` through `Luna_Vega_epoch_15.safetensors` (checkpoints)
- `log.txt` (training log)
- `metadata.json` (training config)

### **File Location**
```
/content/drive/MyDrive/Lunas/Luna_Vega/output/
```

---

## 🎨 **Testing the LoRA**

### **Prompt Template**
```
[subject description], Luna Vega style, professional photography, 
dramatic lighting, highly detailed, 8k
```

### **Negative Prompt**
```
ugly, duplicate, morbid, mutilated, poorly drawn hands, 
poorly drawn face, deformed, blurry, lowres, mutated hands, 
cropped, worst quality, low quality, jpeg artifacts, signature, 
watermark, username, out of frame
```

### **Recommended Settings for Generation**
- **Model:** SD XL 1.0 or Z Turbo
- **Sampler:** DPM++ 2M Karras (matching training)
- **Steps:** 30-40
- **CFG Scale:** 5-7
- **LoRA Weight:** 0.6-0.8 (start at 0.7)

---

## 💡 **Tips for Best Results**

1. **Use High-Quality Images:** 1024x1024 minimum
2. **Consistent Style:** All images should match Luna Vega aesthetic
3. **Proper Captioning:** Be descriptive and consistent
4. **Monitor Training:** Watch for overfitting (loss too low)
5. **Test Early Checkpoints:** Epoch 5-8 often better than final
6. **Adjust LoRA Weight:** 0.6-0.8 usually optimal
7. **Use Same Sampler:** DPM++ 2M Karras for consistency

---

## 🆘 **Troubleshooting**

### **Issue: Training Crashes**
- **Solution:** Reduce batch size to 1, enable gradient checkpointing

### **Issue: Poor Quality Results**
- **Solution:** Increase repeats, adjust LoRA weight, check image quality

### **Issue: Overfitting**
- **Solution:** Reduce epochs, increase learning rate, use early checkpoint

### **Issue: Color Washout**
- **Solution:** Enable multi_noise, adjust color augmentation

### **Issue: GPU Out of Memory**
- **Solution:** Reduce batch size, enable cache_latents, use AdamW8bit

---

## 📁 **File Organization**

```
/home/medy/Documents/apos-agent/
├── main avatar/                    # 12 training images
│   ├── image1.png
│   ├── image2.png
│   └── ...
├── LORA_TRAINING_CONFIG.md         # This file
├── CURRENT_STATUS.md               # Project status
└── memory/                         # Training logs & results
    └── Luna_Vega/
        ├── output/                 # Trained LoRA files
        └── logs/                   # Training logs
```

---

## ✅ **Next Steps**

1. **Configure Cell 3** with settings above
2. **Upload 12 images** to Google Drive
3. **Run training cells** in order
4. **Monitor progress** via Colab output
5. **Download final LoRA** when complete
6. **Test generation** with trained model
7. **Deploy to production** (social media, etc.)

---

**Training Time:** ~2-3 hours  
**Cost:** FREE (Colab free tier)  
**GPU:** T4 (12.67 GB RAM)  
**Status:** Ready to start  

🚀 **Let's train!**
