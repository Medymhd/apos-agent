# ============================================================================
# LUNA VEGA - HYPER-REALISTIC IMAGE GENERATION (KAGGLE P100 STABLE)
# Uses device_map="balanced" + offload_folder for maximum stability
# Can use EITHER Flux.1 Schnell OR Flux.1 Dev (just change MODEL_ID below)
# 
# Model: Flux.1 Schnell (default) - 4 steps, guidance 0.0
# Alternative: Flux.1 Dev - 25 steps, guidance 3.5 (slower but higher quality)
# ============================================================================

import torch
import os
from diffusers import FluxPipeline
from PIL import Image
import random
import zipfile
from IPython.display import FileLink

# ============================================================================
# CONFIGURATION - CHANGE THESE SETTINGS
# ============================================================================

# Choose your model:
# Option 1: "black-forest-labs/FLUX.1-schnell" (fast, 4 steps, guidance 0.0) - CARTOONISH
# Option 2: "black-forest-labs/FLUX.1-dev" (slower, 25 steps, guidance 3.5) - PHOTOREALISTIC ✅
MODEL_ID = "black-forest-labs/FLUX.1-dev"

# Your Hugging Face token (required for both models now)
HF_TOKEN = os.environ.get("HF_TOKEN", "")

# Offload directory (uses disk space instead of RAM - CRITICAL for stability!)
OFFLOAD_DIR = "/kaggle/working/offload"

# Output directory for generated images
OUTPUT_DIR = "/kaggle/working/luna_vega_hyperrealistic"

# Generation settings based on model
if "schnell" in MODEL_ID.lower():
    # Schnell settings (Gemini optimized)
    NUM_INFERENCE_STEPS = 4
    GUIDANCE_SCALE = 0.0
    print("🚀 Using Flux.1 Schnell (FAST - 4 steps, guidance 0.0)")
else:
    # Dev settings (higher quality, slower)
    NUM_INFERENCE_STEPS = 25
    GUIDANCE_SCALE = 3.5
    print("🎨 Using Flux.1 Dev (HIGH QUALITY - 25 steps, guidance 3.5)")

RESOLUTION = 1024  # 1024 for full quality, 768 if OOM occurs
SEED_BASE = 42

# ============================================================================
# CELL 1: LOAD FLUX.1 PIPELINE (STABILITY FIX)
# ============================================================================
print("=" * 80)
print("📦 CELL 1: LOADING FLUX.1 MODEL")
print("=" * 80)

os.makedirs(OFFLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"\n⏳ Initializing {MODEL_ID}...")

# Clear any previous pipe from memory (prevents conflicts)
if 'pipe' in locals():
    del pipe
torch.cuda.empty_cache()

try:
    # CRITICAL: device_map="balanced" spreads load across CPU/GPU/disk
    # This is the KEY to running Flux.1 on P100 (16GB VRAM)
    pipe = FluxPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.float16,
        token=HF_TOKEN,
        low_cpu_mem_usage=True,
        device_map="balanced",  # Spreads model across CPU/GPU intelligently
        offload_folder=OFFLOAD_DIR,  # Uses disk as overflow (CRITICAL!)
    )
    
    # These are crucial for P100 to handle 1024x1024 images
    pipe.enable_vae_slicing()
    pipe.enable_attention_slicing()
    
    print("\n✅ Pipeline loaded successfully!")
    print(f"   Model: {MODEL_ID}")
    print(f"   Steps: {NUM_INFERENCE_STEPS}")
    print(f"   Guidance: {GUIDANCE_SCALE}")
    print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
    print(f"   Offload folder: {OFFLOAD_DIR}")
    print("🚀 Ready to generate!\n")
    
except Exception as e:
    print(f"\n❌ ERROR loading model: {e}")
    print("\nTroubleshooting:")
    print("1. Check Internet is ON in Kaggle sidebar settings")
    print("2. Verify HF token is valid")
    print("3. Try restarting the notebook kernel")
    raise

# ============================================================================
# CELL 2: LUNA VEGA COMPREHENSIVE DESCRIPTION
# ============================================================================
print("\n" + "=" * 80)
print("🎨 CELL 2: LUNA VEGA PERSONA DEFINITION")
print("=" * 80)

LUNA_BASE_DESCRIPTION = """
luna_vega, stunningly beautiful 24-year-old woman, Mediterranean Spanish heritage,
perfect symmetrical face, oval face shape, high forehead, 
large expressive hazel eyes (green-brown heterochromia), long thick eyelashes,
well-defined arched eyebrows (dark brown), 
straight refined nose, high prominent cheekbones,
full luscious lips (natural pink), defined cupid's bow,
strong jawline, smooth porcelain skin texture with natural pores,
long wavy dark brown hair (chestnut with auburn highlights),
athletic curvy feminine physique, toned arms, defined collarbones,
height 5'7" (170cm), elegant posture, confident gaze
"""

QUALITY_MODIFIERS = """
(masterpiece, best quality, ultra-detailed:1.2), 
photorealistic, hyperrealistic, 8k uhd, professional photography,
detailed skin texture (visible pores, natural skin imperfections),
detailed eyes (iris reflections, limbal ring), detailed hair strands,
cinematic lighting, depth of field, bokeh,
shot on Sony A7R IV, 85mm f/1.4 GM lens,
color graded, film grain, HDR, ray tracing
"""

print("\n✅ Luna Vega persona defined:")
print(f"   Age: 24 years old")
print(f"   Heritage: Mediterranean Spanish")
print(f"   Eyes: Hazel (green-brown)")
print(f"   Hair: Long wavy dark brown")
print(f"   Physique: Athletic curvy")
print(f"   Style: Hyper-realistic photography")

# ============================================================================
# CELL 3: PROMPT LIBRARY BY CATEGORY
# ============================================================================
print("\n" + "=" * 80)
print("📝 CELL 3: PROMPT LIBRARY")
print("=" * 80)

PROMPTS_BY_CATEGORY = {
    
    "portrait": [
        f"{LUNA_BASE_DESCRIPTION}, professional headshot portrait, studio lighting, neutral gray background, direct eye contact, subtle smile, confident expression, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, close-up portrait, golden hour sunlight, warm glow on face, outdoor natural setting, soft breeze blowing hair, dreamy expression looking into distance, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, dramatic portrait, Rembrandt lighting, chiaroscuro effect, dark moody background, intense gaze, mysterious atmosphere, film noir aesthetic, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, natural makeup look, fresh faced, morning light through window, bedroom setting, casual intimate vibe, soft smile, relaxed pose, lifestyle portrait, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, glamorous portrait, red lipstick, smoky eye makeup, evening gown, elegant updo hairstyle, sophisticated luxury, high fashion aesthetic, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, athletic portrait, sportswear outfit, gym setting, determined expression, sweat on skin, post-workout glow, fitness motivation aesthetic, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, artistic portrait, silhouette against sunset, profile view, wind-swept hair, dramatic sky, emotional evocative, fine art photography, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, corporate business portrait, professional blazer, office environment, confident power pose, executive presence, leadership qualities, {QUALITY_MODIFIERS}",
    ],
    
    "lifestyle": [
        f"{LUNA_BASE_DESCRIPTION}, sitting in cozy Parisian cafe, drinking espresso, casual chic outfit, warm ambient lighting, relaxed weekend vibe, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, walking on Mediterranean beach at sunset, flowing summer dress, ocean waves, golden hour lighting, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, working from modern minimalist apartment, laptop on desk, natural daylight, focused productive mood, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, yoga session at sunrise, mountain viewpoint, athletic wear, meditation pose, peaceful serene expression, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, cooking in modern kitchen, preparing healthy meal, fresh ingredients, smiling at camera, {QUALITY_MODIFIERS}",
    ],
    
    "modeling": [
        f"{LUNA_BASE_DESCRIPTION}, high fashion photoshoot, designer haute couture gown, professional studio lighting, dramatic pose, vogue magazine style, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, swimsuit modeling on luxury yacht, Mediterranean sea background, bikini, sun-kissed skin, confident pose, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, lingerie fashion shoot, boudoir setting, silk sheets, soft romantic lighting, sensual but tasteful, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, street style fashion, urban Tokyo backdrop, trendy layered outfit, edgy confident attitude, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, fitness modeling, gym workout scene, leggings sports bra, flexing muscles, determined powerful expression, {QUALITY_MODIFIERS}",
    ],
    
    "tech_business": [
        f"{LUNA_BASE_DESCRIPTION}, tech conference keynote speaker, stage with spotlight, professional presentation, thought leader presence, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, startup office environment, whiteboard with ideas, casual business attire, innovative creative workspace, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, podcast recording studio, professional microphone, headphones, engaged conversation, content creator setup, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, coding session late night, multiple monitors, dark mode IDE, focused developer flow state, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, business meeting boardroom, presenting to executives, confident body language, leadership role, {QUALITY_MODIFIERS}",
    ],
    
    "romantic_intimate": [
        f"{LUNA_BASE_DESCRIPTION}, candlelit dinner for two, wine glasses, intimate restaurant setting, romantic atmosphere, soft warm lighting, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, bedroom morning selfie, silk pajamas, tousled bedhead hair, natural no-makeup look, soft window light, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, bubble bath relaxation, rose petals, candles surrounding, spa self-care ritual, luxurious pampering, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, lace lingerie on velvet chaise lounge, boudoir photography, dramatic shadows, seductive confident pose, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, romantic balcony view at night, city lights background, elegant cocktail dress, wine in hand, {QUALITY_MODIFIERS}",
    ],
    
    "travel_adventure": [
        f"{LUNA_BASE_DESCRIPTION}, exploring ancient Rome Colosseum, tourist sightseeing, summer sundress, camera in hand, wanderlust adventure, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, hiking mountain trail, athletic outdoor gear, breathtaking valley viewpoint, active adventurous lifestyle, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, Santorini Greece vacation, iconic blue domes background, white dress, Mediterranean sea view, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, desert safari Dubai, luxury 4x4 vehicle, Arabian desert dunes, adventurous excursion, {QUALITY_MODIFIERS}",
        f"{LUNA_BASE_DESCRIPTION}, Northern Lights Iceland, aurora borealis night sky, winter coat hat, magical celestial phenomenon, {QUALITY_MODIFIERS}",
    ],
}

total_prompts = sum(len(prompts) for prompts in PROMPTS_BY_CATEGORY.values())

print(f"\n📊 Prompt Library Summary:")
for category, prompts in PROMPTS_BY_CATEGORY.items():
    print(f"   {category:20} {len(prompts):2} prompts")
print(f"   {'TOTAL':20} {total_prompts:2} prompts")

# ============================================================================
# CELL 4: GENERATION SETTINGS
# ============================================================================
print("\n" + "=" * 80)
print("⚙️  CELL 4: GENERATION SETTINGS")
print("=" * 80)

GENERATION_CONFIG = {
    "width": RESOLUTION,
    "height": RESOLUTION,
    "num_inference_steps": NUM_INFERENCE_STEPS,
    "guidance_scale": GUIDANCE_SCALE,
    "seed_base": SEED_BASE,
    "batch_size": 1,
}

print(f"\n⚙️  Generation Settings:")
print(f"   Resolution: {GENERATION_CONFIG['width']}x{GENERATION_CONFIG['height']}")
print(f"   Steps: {GENERATION_CONFIG['num_inference_steps']}")
print(f"   Guidance Scale: {GENERATION_CONFIG['guidance_scale']}")
print(f"   Batch Size: {GENERATION_CONFIG['batch_size']}")
print(f"   Base Seed: {GENERATION_CONFIG['seed_base']}")

if "schnell" in MODEL_ID.lower():
    print(f"\n   ⚡ SPEED: Each image takes ~15-20 seconds!")
    print(f"      Total time for {total_prompts} images: ~{total_prompts * 0.3:.0f} minutes!")
else:
    print(f"\n   🐌 QUALITY MODE: Each image takes ~60-90 seconds!")
    print(f"      Total time for {total_prompts} images: ~{total_prompts * 1.5:.0f} minutes!")

# ============================================================================
# CELL 5: GENERATE ALL IMAGES
# ============================================================================
print("\n" + "=" * 80)
print("🚀 CELL 5: STARTING MASS GENERATION")
print("=" * 80)

print(f"\n⏳ Generating {total_prompts} hyper-realistic Luna Vega images...")
print(f"   Model: {MODEL_ID}")
print(f"   Stability: device_map='balanced' + offload_folder")
print(f"   Please wait patiently...\n")

generated_count = 0
failed_count = 0
fallback_resolution = False

for category, prompts in PROMPTS_BY_CATEGORY.items():
    cat_dir = f"{OUTPUT_DIR}/{category}"
    os.makedirs(cat_dir, exist_ok=True)
    
    print(f"\n{'='*60}")
    print(f"📸 Generating {category.upper()} images ({len(prompts)} prompts)")
    print(f"{'='*60}")
    
    for i, prompt in enumerate(prompts):
        retry_with_fallback = False
        
        try:
            seed = GENERATION_CONFIG["seed_base"] + generated_count
            generator = torch.Generator("cuda").manual_seed(seed)
            
            current_width = GENERATION_CONFIG["width"]
            current_height = GENERATION_CONFIG["height"]
            
            print(f"\n[{generated_count + 1}/{total_prompts}] {prompt[:80]}...")
            
            # Generate image (NO negative_prompt - Flux ignores it!)
            image = pipe(
                prompt=prompt,
                width=current_width,
                height=current_height,
                num_inference_steps=GENERATION_CONFIG["num_inference_steps"],
                guidance_scale=GENERATION_CONFIG["guidance_scale"],
                generator=generator
            ).images[0]
            
            # Save image
            filename = f"{cat_dir}/luna_{category}_{i+1:03d}_s{seed}.png"
            image.save(filename, "PNG")
            
            generated_count += 1
            print(f"  ✅ Saved: {filename} ({current_width}x{current_height})")
            
        except RuntimeError as e:
            if "out of memory" in str(e).lower() or "cuda out of memory" in str(e).lower():
                print(f"\n  ⚠️  OUT OF MEMORY DETECTED!")
                
                if not fallback_resolution and current_width == 1024:
                    print(f"  🔄 SWITCHING TO FALLBACK RESOLUTION: 768x768")
                    GENERATION_CONFIG["width"] = 768
                    GENERATION_CONFIG["height"] = 768
                    fallback_resolution = True
                    retry_with_fallback = True
                    print(f"  🔄 Retrying at 768x768...\n")
                else:
                    print(f"  ❌ Cannot reduce further. Skipping.")
                    failed_count += 1
                    continue
            else:
                failed_count += 1
                print(f"  ❌ ERROR: {str(e)}")
                continue
        
        # Retry logic for OOM with fallback resolution
        if retry_with_fallback:
            try:
                seed = GENERATION_CONFIG["seed_base"] + generated_count
                generator = torch.Generator("cuda").manual_seed(seed)
                
                image = pipe(
                    prompt=prompt,
                    width=768,
                    height=768,
                    num_inference_steps=GENERATION_CONFIG["num_inference_steps"],
                    guidance_scale=GENERATION_CONFIG["guidance_scale"],
                    generator=generator
                ).images[0]
                
                filename = f"{cat_dir}/luna_{category}_{i+1:03d}_s{seed}.png"
                image.save(filename, "PNG")
                
                generated_count += 1
                print(f"  ✅ SUCCESS at 768x768! Saved: {filename}")
                
            except Exception as e:
                failed_count += 1
                print(f"  ❌ Still failed: {str(e)}")
                continue

print(f"\n{'='*80}")
print(f"🎉 GENERATION COMPLETE!")
print(f"{'='*80}")
print(f"\n📊 SUMMARY:")
print(f"   ✅ Successfully generated: {generated_count} images")
print(f"   ❌ Failed: {failed_count} images")

if fallback_resolution:
    print(f"\n   ⚠️  FALLBACK ACTIVATED:")
    print(f"      Started at: 1024x1024")
    print(f"      Switched to: 768x768 (due to OOM)")
else:
    print(f"\n   ✅ FULL RESOLUTION SUCCESS!")
    print(f"      All images generated at: 1024x1024")

print(f"   📂 Location: {OUTPUT_DIR}/")

# ============================================================================
# CELL 6: KAGGLE-OPTIMIZED DOWNLOAD LINK
# Uses IPython.display.FileLink (Kaggle/Jupyter standard method)
# ============================================================================
print("\n" + "=" * 80)
print("📦 CELL 6: CREATING DOWNLOAD LINK")
print("=" * 80)

import os
import zipfile
from datetime import datetime
from IPython.display import FileLink, display

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
zip_name = f"luna_vega_complete_{timestamp}.zip"
zip_path = f"/kaggle/working/{zip_name}"

print(f"\n⏳ Creating master ZIP archive...")

# Create ZIP
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files_list in os.walk(OUTPUT_DIR):
        for file in files_list:
            if file.endswith('.png'):
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, OUTPUT_DIR)
                zipf.write(file_path, arcname)

file_size_mb = os.path.getsize(zip_path) / (1024 * 1024)

print(f"\n✅ Master ZIP created!")
print(f"📄 File: {zip_path}")
print(f"💾 Size: {file_size_mb:.1f} MB")
print(f"📊 Contains: {generated_count} images organized by category")

print(f"\n🚀 CLICK THE LINK BELOW TO DOWNLOAD:")
# This creates a clickable link in the cell output
display(FileLink(zip_name))

print(f"\n⚠️  If the link above doesn't work, download directly from the 'Output' pane on the right sidebar.")
print(f"\n🎉 LUNA VEGA GENERATION COMPLETE!")
print(f"{'='*80}\n")

# Cleanup offload folder
import shutil
if os.path.exists(OFFLOAD_DIR):
    shutil.rmtree(OFFLOAD_DIR)
