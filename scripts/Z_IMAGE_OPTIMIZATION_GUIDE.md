# 🏆 Z-Image-Turbo: Optimization Guide

**Status:** CLEAR WINNER - Most photorealistic model tested  
**Date:** 2026-02-25  
**Audited by:** Medy (visual inspection of all 4 models)

---

## 📊 Final Model Rankings

| Rank | Model | Realism | Status | Time (33 imgs) |
|------|-------|---------|--------|----------------|
| 🥇 **1st** | **Z-Image-Turbo** | ⭐⭐⭐⭐⭐ | ✅ WINNER | ~25-35 min |
| 🥈 **2nd** | Juggernaut XL | ⭐⭐⭐⭐☆ | ✅ Good backup | 30-45 min |
| 🥉 **3rd** | Flux.1 Dev | ⭐⭐☆☆☆ | ❌ Cancelled | 45-60 min |
| ❌ **4th** | SDXL Turbo+LoRA | N/A | ❌ Failed | N/A |

---

## 🎯 Why Z-Image-Turbo Won

### Strengths:
- ✅ **Most photorealistic** - looks like actual professional photos
- ✅ **No "AI glow"** or animated/cartoonish appearance
- ✅ **Grounded, natural lighting** - realistic shadows and highlights
- ✅ **Natural skin texture** - visible pores, subtle imperfections
- ✅ **Modern digital camera aesthetic** - perfect for social media
- ✅ **Reasonable speed** - 25-35 minutes for 33 images

### User Verdict:
> "Z turbo looks realest" - Medy, after reviewing all 4 models

---

## 🔧 Current Configuration (Working)

```python
MODEL_ID = "Tongyi-MAI/Z-Image-Turbo"
NUM_INFERENCE_STEPS = 9  # 8 DiT forwards
GUIDANCE_SCALE = 0.0  # Required for Turbo models
RESOLUTION = 1024
TORCH_DTYPE = torch.bfloat16

# Memory strategy (CRITICAL):
# 1. Load WITHOUT device_map
pipe = ZImagePipeline.from_pretrained(
    MODEL_ID,
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,
)

# 2. THEN apply sequential offloading
pipe.enable_sequential_cpu_offload(gpu_id=0)
```

---

## 🚀 Optimization Opportunities

### 1. Guidance Scale Tuning ⭐⭐⭐⭐⭐

**Current:** `guidance_scale=0.0` (required for Turbo)

**Experiment:** Try slight variations to see if quality improves:
```python
# Test these values:
GUIDANCE_SCALE = 0.0  # Baseline (current)
GUIDANCE_SCALE = 0.3  # Slight guidance
GUIDANCE_SCALE = 0.5  # Moderate guidance
GUIDANCE_SCALE = 0.7  # Stronger guidance (may lose realism)
```

**Expected Impact:**
- Higher guidance = more prompt adherence, but may introduce artifacts
- Lower guidance = more creative freedom, potentially more natural
- **Recommendation:** Test 0.0 vs 0.3 vs 0.5 with same seed

---

### 2. Inference Steps Tuning ⭐⭐⭐⭐☆

**Current:** `num_inference_steps=9` (8 DiT forwards)

**Experiment:** Increase steps for better quality:
```python
# Test these values:
NUM_INFERENCE_STEPS = 9   # Baseline (fastest, current)
NUM_INFERENCE_STEPS = 11  # 10 DiT forwards (+20% time)
NUM_INFERENCE_STEPS = 13  # 12 DiT forwards (+40% time)
NUM_INFERENCE_STEPS = 15  # 14 DiT forwards (+60% time)
```

**Trade-offs:**
- More steps = better detail, smoother gradients
- More steps = longer generation time (~5-7 sec per extra step)
- **Recommendation:** Test 9 vs 11 vs 13 steps on same prompt

**Time Impact:**
- 9 steps: ~45-60 sec/image (current)
- 11 steps: ~55-70 sec/image (+10-15 sec)
- 13 steps: ~65-85 sec/image (+20-25 sec)
- 15 steps: ~75-100 sec/image (+30-40 sec)

---

### 3. Resolution Testing ⭐⭐⭐☆☆

**Current:** `RESOLUTION=1024` (1024x1024)

**Already optimal** - this is the sweet spot for:
- Maximum quality
- Fits in memory with sequential offload
- Standard social media resolution

**Don't change unless:** Getting OOM errors consistently

---

### 4. Prompt Engineering ⭐⭐⭐⭐⭐

**Current prompts are good, but can be enhanced:**

#### Add These Realism Boosters:
```python
REALISM_BOOSTERS = """
(masterpiece, best quality, ultra-detailed photograph:1.3), 
shot on Sony A7R IV, 85mm f/1.4 GM lens, 
natural skin texture, visible pores, subtle imperfections, 
freckles, fine lines, natural redness, unretouched, 
authentic documentary style, realistic lighting, natural shadows,
film grain, no plastic skin, no airbrushing, no cartoon look,
grounded realistic look, no AI glow, no dreamy effect,
candid moment, unposed, natural expression
"""
```

#### Remove Generic Terms:
- ❌ "beautiful woman" → ✅ specific features
- ❌ "perfect skin" → ✅ "natural skin texture with pores"
- ❌ "flawless" → ✅ "subtle imperfections, authentic"

#### Be More Specific:
```python
# Vague: "professional headshot"
# Specific: "professional headshot, studio softbox lighting, 
#            neutral gray seamless background, direct eye contact,
#            subtle closed-mouth smile, confident expression,
#            shot at f/2.8 for slight background blur"
```

---

### 5. Seed Testing ⭐⭐⭐☆☆

**Current:** Sequential seeds from base (42, 43, 44...)

**Strategy:** Test multiple seeds for same prompt to find "lucky seeds":
```python
# For your BEST prompt, test these seeds:
TEST_SEEDS = [42, 123, 456, 789, 1024, 2048, 4096, 8192]

# Keep the seeds that produce best results
# Use those seeds for production generation
```

**Why:** Some seeds naturally produce more realistic results due to noise pattern

---

### 6. Negative Prompts (If Supported) ⭐⭐☆☆☆

**Current:** `negative_prompt=None` (Z-Image doesn't officially support)

**Experiment:** Try empty string or minimal negative:
```python
# Test if this works:
negative_prompt = "cartoon, anime, cgi, 3d render, plastic, airbrushed"

# Or leave as None if it causes errors
```

---

## 📋 Optimization Testing Protocol

### Phase 1: Baseline Confirmation
Run current settings to confirm quality:
```python
GUIDANCE_SCALE = 0.0
NUM_INFERENCE_STEPS = 9
SEED = 42
PROMPT = "Your best performing prompt from current batch"
```

Generate 1 image, save as `baseline.png`

---

### Phase 2: Guidance Scale Test
Keep everything else constant, vary guidance:
```python
# Generate 4 images with same prompt/seed:
guidance_scales = [0.0, 0.3, 0.5, 0.7]

for i, gs in enumerate(guidance_scales):
    image = pipe(prompt, guidance_scale=gs, ...).images[0]
    image.save(f"guidance_test_{gs}.png")
```

**Evaluate:** Which looks most natural? Least AI-like?

---

### Phase 3: Step Count Test
Use best guidance from Phase 2, vary steps:
```python
# Generate 3 images:
step_counts = [9, 11, 13]

for i, steps in enumerate(step_counts):
    image = pipe(prompt, num_inference_steps=steps, ...).images[0]
    image.save(f"steps_test_{steps}.png")
```

**Evaluate:** Is quality improvement worth extra time?

---

### Phase 4: Prompt Enhancement Test
Use best settings from Phases 2-3, test enhanced prompts:
```python
# Original prompt vs Enhanced prompt
original = "professional headshot, studio lighting..."
enhanced = "professional headshot, studio softbox lighting, 
            natural skin texture with visible pores,
            subtle freckles, authentic unretouched..."

# Generate both with same seed/settings
```

**Evaluate:** Does enhanced prompt produce noticeably better results?

---

### Phase 5: Seed Lottery
Use best settings from Phases 2-4, test multiple seeds:
```python
seeds = [42, 123, 456, 789, 1024, 2048, 4096, 8192, 16384, 32768]

for seed in seeds:
    image = pipe(prompt, generator=torch.Generator("cuda").manual_seed(seed))
    image.save(f"seed_test_{seed}.png")
```

**Evaluate:** Which 3-5 seeds produce best results? Use those for production.

---

## 🎯 Recommended Production Settings (After Testing)

### Conservative (Safe Bet):
```python
GUIDANCE_SCALE = 0.0  # Proven working
NUM_INFERENCE_STEPS = 9  # Fastest
RESOLUTION = 1024
Enhanced prompts with specificity
Best 5-10 seeds from testing
```

**Time:** ~25-35 minutes for 33 images  
**Quality:** Proven excellent (current results)

---

### Optimized (If Testing Shows Improvement):
```python
GUIDANCE_SCALE = 0.3  # If Phase 2 shows improvement
NUM_INFERENCE_STEPS = 11  # If Phase 3 shows worth it
RESOLUTION = 1024
Highly specific enhanced prompts
Top 3-5 "lucky seeds" only
```

**Time:** ~35-45 minutes for 33 images  
**Quality:** Potentially even more realistic

---

### Maximum Quality (Diminishing Returns):
```python
GUIDANCE_SCALE = 0.5  # If significantly better
NUM_INFERENCE_STEPS = 13  # Best quality/speed ratio
RESOLUTION = 1024
Meticulously crafted prompts per category
Only proven "golden seeds"
```

**Time:** ~45-60 minutes for 33 images  
**Quality:** Marginal improvement over Optimized?

---

## 📁 File Organization for Testing

Create test structure:
```
/content/Z_image_optimization_tests/
├── 01_baseline/
│   └── baseline_settings.png
├── 02_guidance_test/
│   ├── guidance_0.0.png
│   ├── guidance_0.3.png
│   ├── guidance_0.5.png
│   └── guidance_0.7.png
├── 03_steps_test/
│   ├── steps_9.png
│   ├── steps_11.png
│   └── steps_13.png
├── 04_prompt_test/
│   ├── original_prompt.png
│   └── enhanced_prompt.png
├── 05_seed_test/
│   ├── seed_42.png
│   ├── seed_123.png
│   └── ...
└── RESULTS.md  ← Document findings here
```

---

## 🏆 Decision Matrix

After testing, choose based on:

| Priority | Choose This |
|----------|-------------|
| **Speed + Quality** | Conservative settings |
| **Best Balance** | Optimized settings |
| **Maximum Quality** | Maximum Quality settings |
| **Volume Production** | Conservative (faster iteration) |
| **Premium Content** | Optimized or Max Quality |

---

## 💡 Pro Tips

### 1. Batch Test Efficiently
Test all variations in ONE Kaggle session:
- Load model once (saves 3-5 minutes)
- Run all tests sequentially
- Download all results together

### 2. Document Everything
For each test image, note:
- Settings used (guidance, steps, seed)
- Subjective quality rating (1-10)
- Specific observations ("skin looks more natural", "eyes sharper")

### 3. Trust Your Eyes
Numbers don't matter as much as visual quality:
- If 0.3 guidance looks better than 0.0, use 0.0
- If 9 steps looks same as 13, stick with 9 (faster!)
- Your judgment > theoretical optimization

### 4. Focus on Weak Categories
If certain categories (e.g., romantic_intimate) look less realistic:
- Create category-specific prompts
- Test different seeds per category
- May need category-specific tuning

---

## 🚀 Next Steps (Action Plan)

### TODAY (Quick Wins):
1. ✅ Review current 33 Z-Image-Turbo images
2. ✅ Identify top 5 best images (note seeds/prompts)
3. ✅ Identify weakest category (needs improvement)
4. ✅ Document what makes best images look realistic

### TOMORROW (Optimization):
1. Run guidance scale test (0.0 vs 0.3 vs 0.5)
2. Run step count test (9 vs 11 vs 13)
3. Compare results, pick winners
4. Update script with optimal settings

### THIS WEEK (Production):
1. Generate 150-200 images with optimized settings
2. Organize by platform/category
3. Select profile pictures
4. Prepare for launch

### LAUNCH READY:
- [ ] 150-200 high-quality images
- [ ] Organized in folders by platform
- [ ] Profile pics selected for each platform
- [ ] Bios written and optimized
- [ ] Posting schedule created
- [ ] Analytics tracking set up

---

## 📊 Expected Timeline

| Task | Time | Output |
|------|------|--------|
| Optimization testing | 2-3 hours | Optimal settings identified |
| Full library generation | 3-4 hours | 150-200 images |
| Review & selection | 1-2 hours | Curated collection |
| Platform setup | 2-3 hours | Profiles ready |
| **TOTAL** | **8-12 hours** | **LAUNCH READY** |

---

## 🎯 Bottom Line

**Z-Image-Turbo is your winner.** Current settings already produce excellent results. Optimization can make them even better, but don't let perfect be enemy of good.

**Recommended approach:**
1. Quick optimization tests (2-3 hours max)
2. Generate full library with best settings found
3. LAUNCH and start monetizing
4. Iterate based on audience response

The market will tell you what works better than endless tweaking! 🚀

---

_Generated by APOS for Luna Vega Project_  
_Last Updated: 2026-02-25 19:47 EAT_  
_Model: Z-Image-Turbo (CLEAR WINNER)_  
_Status: Ready for optimization → production → launch_
