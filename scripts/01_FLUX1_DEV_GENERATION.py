# ============================================================================
# LUNA VEGA - MAXIMUM REALISM (FLUX.1 DEV)
# Best for: High-quality photorealistic images with excellent detail
# Model: Flux.1 Dev - 25 steps, guidance 3.5
# Time: ~45-60 minutes for 33 images
# ============================================================================

import torch
import os
from diffusers import FluxPipeline
from PIL import Image
import zipfile
from datetime import datetime
from IPython.display import FileLink, display

# ============================================================================
# CONFIGURATION
# ============================================================================

MODEL_ID = "black-forest-labs/FLUX.1-dev"
HF_TOKEN = os.environ.get("HF_TOKEN", "")
OFFLOAD_DIR = "/kaggle/working/offload"
OUTPUT_DIR = "/kaggle/working/luna_vega_flux1_dev"

# Flux.1 Dev settings
NUM_INFERENCE_STEPS = 25
GUIDANCE_SCALE = 3.5
RESOLUTION = 1024
SEED_BASE = 42

print("🎨 LUNA VEGA - FLUX.1 DEV GENERATOR")
print("=" * 80)
print(f"   Model: {MODEL_ID}")
print(f"   Steps: {NUM_INFERENCE_STEPS}")
print(f"   Guidance: {GUIDANCE_SCALE}")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"   Estimated time: 45-60 minutes")
print("=" * 80)

# ============================================================================
# CELL 1: LOAD MODEL
# ============================================================================
print("\n📦 CELL 1: LOADING FLUX.1 DEV MODEL")
print("=" * 80)

os.makedirs(OFFLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"\n⏳ Initializing {MODEL_ID}...")

if 'pipe' in locals():
    del pipe
torch.cuda.empty_cache()

try:
    # FLUX-STYLE LOADING: device_map="balanced" + offload_folder
    # Same approach as KAGGLE_HYPERREALISTIC_GENERATION.py
    
    print("⏳ Loading with balanced device mapping...")
    
    pipe = FluxPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.float16,
        token=HF_TOKEN,
        low_cpu_mem_usage=True,
        device_map="balanced",      # CRITICAL: Smart CPU/GPU/disk distribution
        offload_folder=OFFLOAD_DIR, # CRITICAL: Disk overflow
    )
    
    # Enable memory optimizations (same as main Flux script)
    pipe.enable_vae_slicing()
    pipe.enable_attention_slicing()
    
    print("\n✅ Pipeline loaded successfully!")
    print(f"   Model: {MODEL_ID}")
    print(f"   Steps: {NUM_INFERENCE_STEPS}")
    print(f"   Guidance: {GUIDANCE_SCALE}")
    print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
    print(f"   Offload folder: {OFFLOAD_DIR}")
    print(f"   Memory strategy: device_map='balanced'")
    print(f"\n🚀 Ready to generate at FULL 1024x1024 resolution!")
    print(f"   ⏳ Estimated time: ~45-60 minutes for 33 images")
    
except Exception as e:
    print(f"\n❌ ERROR loading model: {e}")
    print("\n🔧 TROUBLESHOOTING:")
    print("   1. Check internet connection in Kaggle settings")
    print("   2. Verify HF token is valid")
    print("\n💡 ALTERNATIVES if this fails:")
    print("   - Juggernaut XL: 02_JUGGERNAUT_XL_GENERATION.py (proven working)")
    print("   - SDXL Turbo + LoRA: 04_SDXL_TURBO_REALISTIC_LORA_GENERATION.py (faster)")
    raise

# ============================================================================
# CELL 2: LUNA VEGA PERSONA
# ============================================================================
print("\n🎨 CELL 2: LUNA VEGA PERSONA DEFINITION")
print("=" * 80)

LUNA_BASE = """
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

REALISM_BOOSTERS = """
(masterpiece, best quality, ultra-detailed:1.3), 
photorealistic, RAW photograph, shot on Sony A7R IV, 
85mm f/1.4 GM lens, natural skin texture, visible pores, 
subtle skin imperfections, freckles, fine lines, 
realistic lighting, natural shadows, high contrast,
film grain, unretouched, authentic, documentary style,
no AI artifacts, no plastic skin, no cartoon look
"""

print("✅ Luna Vega persona + realism boosters loaded")

# ============================================================================
# CELL 3: PROMPT LIBRARY
# ============================================================================
print("\n📝 CELL 3: PROMPT LIBRARY")
print("=" * 80)

PROMPTS = {
    "portrait": [
        f"{LUNA_BASE}, professional headshot portrait, studio lighting, neutral gray background, direct eye contact, subtle smile, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, close-up portrait, golden hour sunlight, warm glow, outdoor natural setting, soft breeze, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, dramatic portrait, Rembrandt lighting, chiaroscuro, dark moody background, intense gaze, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, natural makeup, fresh faced, morning light through window, bedroom, casual intimate, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, glamorous portrait, red lipstick, smoky eye, evening gown, elegant updo, high fashion, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, athletic portrait, sportswear, gym setting, determined expression, sweat on skin, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, artistic portrait, silhouette against sunset, profile view, wind-swept hair, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, corporate business portrait, professional blazer, office, confident power pose, {REALISM_BOOSTERS}",
    ],
    
    "lifestyle": [
        f"{LUNA_BASE}, sitting in cozy Parisian cafe, espresso, casual chic, warm ambient lighting, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, walking on Mediterranean beach at sunset, flowing summer dress, ocean waves, golden hour, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, working from modern apartment, laptop, natural daylight, focused productive mood, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, yoga at sunrise, mountain viewpoint, athletic wear, meditation pose, peaceful, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, cooking in modern kitchen, healthy meal, fresh ingredients, smiling, {REALISM_BOOSTERS}",
    ],
    
    "modeling": [
        f"{LUNA_BASE}, high fashion photoshoot, designer gown, professional studio lighting, dramatic pose, vogue style, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, swimsuit on luxury yacht, Mediterranean sea, bikini, sun-kissed skin, confident, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, lingerie fashion shoot, boudoir, silk sheets, soft romantic lighting, sensual tasteful, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, street style fashion, urban Tokyo backdrop, trendy outfit, edgy confident, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, fitness modeling, gym workout, leggings sports bra, flexing muscles, powerful, {REALISM_BOOSTERS}",
    ],
    
    "tech_business": [
        f"{LUNA_BASE}, tech conference keynote speaker, stage spotlight, professional presentation, thought leader, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, startup office, whiteboard ideas, casual business attire, innovative workspace, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, podcast recording studio, microphone, headphones, engaged conversation, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, coding late night, multiple monitors, dark mode IDE, focused developer flow, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, business meeting boardroom, presenting to executives, confident body language, {REALISM_BOOSTERS}",
    ],
    
    "romantic_intimate": [
        f"{LUNA_BASE}, candlelit dinner, wine glasses, intimate restaurant, romantic atmosphere, warm lighting, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, bedroom morning selfie, silk pajamas, tousled hair, natural no-makeup, soft window light, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, bubble bath, rose petals, candles, spa self-care, luxurious pampering, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, lace lingerie on velvet chaise, boudoir photography, dramatic shadows, seductive, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, romantic balcony at night, city lights, elegant cocktail dress, wine, {REALISM_BOOSTERS}",
    ],
    
    "travel_adventure": [
        f"{LUNA_BASE}, exploring Rome Colosseum, tourist sightseeing, summer sundress, camera, wanderlust, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, hiking mountain trail, athletic outdoor gear, breathtaking valley viewpoint, adventurous, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Santorini Greece, blue domes background, white dress, Mediterranean sea view, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, desert safari Dubai, luxury 4x4, Arabian desert dunes, adventurous excursion, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Northern Lights Iceland, aurora borealis, winter coat hat, magical phenomenon, {REALISM_BOOSTERS}",
    ],
}

total_prompts = sum(len(p) for p in PROMPTS.values())
print(f"📊 Loaded {total_prompts} prompts across {len(PROMPTS)} categories")

# ============================================================================
# CELL 4: GENERATE ALL IMAGES
# ============================================================================
print("\n🚀 CELL 4: STARTING GENERATION")
print("=" * 80)
print(f"⏳ Generating {total_prompts} images with Flux.1 Dev...")
print(f"   Estimated time: ~45-60 minutes")
print(f"   Please wait patiently...\n")

generated_count = 0
failed_count = 0

for category, prompts in PROMPTS.items():
    cat_dir = f"{OUTPUT_DIR}/{category}"
    os.makedirs(cat_dir, exist_ok=True)
    
    print(f"\n{'='*60}")
    print(f"📸 {category.upper()} ({len(prompts)} prompts)")
    print(f"{'='*60}")
    
    for i, prompt in enumerate(prompts):
        try:
            seed = SEED_BASE + generated_count
            generator = torch.Generator("cuda").manual_seed(seed)
            
            print(f"\n[{generated_count + 1}/{total_prompts}] Generating...")
            
            image = pipe(
                prompt=prompt,
                width=RESOLUTION,
                height=RESOLUTION,
                num_inference_steps=NUM_INFERENCE_STEPS,
                guidance_scale=GUIDANCE_SCALE,
                generator=generator
            ).images[0]
            
            filename = f"{cat_dir}/luna_{category}_{i+1:03d}_s{seed}.png"
            image.save(filename, "PNG")
            
            generated_count += 1
            print(f"  ✅ Saved: {filename} ({RESOLUTION}x{RESOLUTION})")
            
        except Exception as e:
            failed_count += 1
            print(f"  ❌ ERROR: {e}")
            continue

print(f"\n{'='*80}")
print(f"🎉 GENERATION COMPLETE!")
print(f"{'='*80}")
print(f"✅ Generated: {generated_count} images")
print(f"❌ Failed: {failed_count} images")
print(f"📂 Location: {OUTPUT_DIR}/")

# ============================================================================
# CELL 5: CREATE DOWNLOAD LINK
# ============================================================================
print("\n📦 CELL 5: CREATING DOWNLOAD LINK")
print("=" * 80)

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
zip_name = f"luna_vega_flux1_dev_{timestamp}.zip"
zip_path = f"/kaggle/working/{zip_name}"

print(f"\n⏳ Creating ZIP archive...")

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files_list in os.walk(OUTPUT_DIR):
        for file in files_list:
            if file.endswith('.png'):
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, OUTPUT_DIR)
                zipf.write(file_path, arcname)

file_size_mb = os.path.getsize(zip_path) / (1024 * 1024)

print(f"✅ ZIP created: {file_size_mb:.1f} MB")
print(f"\n🚀 CLICK THE LINK BELOW TO DOWNLOAD:")
display(FileLink(zip_name))
print(f"\n⚠️  If link doesn't work, use Output pane on right sidebar.")
print(f"\n💜 LUNA VEGA (FLUX.1 DEV) READY! 🚀")
print("=" * 80)

# Cleanup
import shutil
if os.path.exists(OFFLOAD_DIR):
    shutil.rmtree(OFFLOAD_DIR)
