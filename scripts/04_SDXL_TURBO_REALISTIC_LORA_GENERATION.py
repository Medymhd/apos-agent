# ============================================================================
# LUNA VEGA - SNAPSHOT AESTHETIC (SDXL TURBO + REALISTIC LORA)
# Best for: Fast "found footage" authentic look, snapshot aesthetic
# Model: SDXL Turbo + RealVisXL LoRA for maximum authenticity
# Time: ~15-20 minutes for 33 images
# ============================================================================

import torch
import os
from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
from PIL import Image
import zipfile
from datetime import datetime
from IPython.display import FileLink, display

# ============================================================================
# CONFIGURATION
# ============================================================================

# Base model: SDXL Turbo (fast generation)
BASE_MODEL_ID = "stabilityai/sdxl-turbo"

# LoRA for photorealism (choose one):
# Option 1: RealVisXL V4.0 (best overall realism)
# Option 2: Analog Film (vintage film look)
# Option 3: Hyper-Realism (ultra-detailed skin)
LORA_PATH = "SG161222/RealVisXL_V4.0_LoRA"  # Most popular realistic LoRA
LORA_WEIGHT = 0.8  # Strength: 0.7-1.0 (higher = more realistic but less creative)

HF_TOKEN = os.environ.get("HF_TOKEN", "")
OFFLOAD_DIR = "/kaggle/working/offload"
OUTPUT_DIR = "/kaggle/working/luna_vega_sdxl_turbo_lora"

# SDXL Turbo settings (optimized for speed + LoRA quality)
NUM_INFERENCE_STEPS = 4  # Turbo mode: only 4 steps needed!
GUIDANCE_SCALE = 0.0  # Turbo uses classifier-free guidance internally
RESOLUTION = 1024
SEED_BASE = 42

print("📸 LUNA VEGA - SDXL TURBO + REALISTIC LORA")
print("=" * 80)
print(f"   Base Model: {BASE_MODEL_ID}")
print(f"   LoRA: {LORA_PATH} (weight: {LORA_WEIGHT})")
print(f"   Steps: {NUM_INFERENCE_STEPS} (turbo mode)")
print(f"   Guidance: {GUIDANCE_SCALE}")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"   Estimated time: 15-20 minutes")
print(f"   Speciality: Authentic 'snapshot' aesthetic, found footage look")
print("=" * 80)

# ============================================================================
# CELL 1: LOAD MODEL + LORA
# ============================================================================
print("\n📦 CELL 1: LOADING SDXL TURBO + REALISTIC LORA")
print("=" * 80)

os.makedirs(OFFLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"\n⏳ Initializing {BASE_MODEL_ID}...")
print(f"   Loading LoRA: {LORA_PATH}")

if 'pipe' in locals():
    del pipe
torch.cuda.empty_cache()

try:
    # FLUX-STYLE LOADING: device_map="balanced" + offload_folder
    # Same approach as KAGGLE_HYPERREALISTIC_GENERATION.py for maximum stability
    
    print("⏳ Loading with balanced device mapping (Flux-style)...")
    
    pipe = StableDiffusionXLPipeline.from_pretrained(
        BASE_MODEL_ID,
        torch_dtype=torch.float16,
        variant="fp16",
        use_safetensors=True,
        token=HF_TOKEN,
        low_cpu_mem_usage=True,
        device_map="balanced",      # CRITICAL: Smart CPU/GPU/disk distribution
        offload_folder=OFFLOAD_DIR, # CRITICAL: Disk overflow
    )
    
    # Use DPM Solver for turbo models
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
    
    # Load RealVisXL LoRA for photorealism
    print(f"\n   Applying LoRA: {LORA_PATH}...")
    pipe.load_lora_weights(LORA_PATH, adapter_name="realistic")
    pipe.set_adapters(["realistic"], adapter_weights=[LORA_WEIGHT])
    print(f"   ✅ LoRA applied with weight: {LORA_WEIGHT}")
    
    # Enable memory optimizations (same as Flux script)
    pipe.enable_vae_slicing()
    pipe.enable_attention_slicing()
    
    print("\n✅ Pipeline loaded successfully!")
    print(f"   Model: {BASE_MODEL_ID} + {LORA_PATH}")
    print(f"   Steps: {NUM_INFERENCE_STEPS}")
    print(f"   Guidance: {GUIDANCE_SCALE}")
    print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
    print(f"   Offload folder: {OFFLOAD_DIR}")
    print(f"   Memory strategy: device_map='balanced' (like Flux)")
    print(f"\n   ⚡ TURBO MODE: ~25-35 seconds per image!")
    print(f"   Total estimated time: 15-20 minutes for 33 images")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print("\n🔧 TROUBLESHOOTING:")
    print("   1. Check internet connection in Kaggle settings")
    print("   2. Verify HF token is valid")
    print("   3. Try alternative LoRA: 'albedobase/XL-1.0'")
    print("\n💡 ALTERNATIVE if this fails:")
    print("   - Juggernaut XL: 02_JUGGERNAUT_XL_GENERATION.py (proven working)")
    raise

# ============================================================================
# CELL 2: LUNA VEGA PERSONA
# ============================================================================
print("\n🎨 CELL 2: LUNA VEGA PERSONA DEFINITION")
print("=" * 80)

LUNA_BASE = """
luna_vega, stunningly beautiful 24-year-old woman, Mediterranean Spanish heritage,
oval face shape, large expressive hazel eyes (green-brown), long thick eyelashes,
well-defined arched eyebrows (dark brown), straight refined nose, high cheekbones,
full luscious lips (natural pink), strong jawline, 
long wavy dark brown hair (chestnut with auburn highlights),
athletic curvy feminine physique, height 5'7" (170cm), elegant posture
"""

REALISM_BOOSTERS = """
(masterpiece, best quality, raw photograph:1.4), 
shot on iPhone 15 Pro, natural lighting, candid snapshot,
authentic moment, unposed, documentary style, street photography,
natural skin texture, visible pores, subtle imperfections,
film grain, light leaks, slight motion blur, real life moment,
no retouching, no airbrushing, found footage aesthetic
"""

NEGATIVE_PROMPT = """
ugly, deformed, noisy, blurry, low contrast, distorted, disfigured, 
bad anatomy, extra limbs, mutated hands, poorly drawn hands, 
poorly drawn face, mutation, cloned face, worst quality, low quality, 
watermark, signature, text, username, error, 
plastic skin, airbrushed, cartoon, anime, cgi, 3d render, 
oversaturated, hdr, fake, artificial, studio lighting, posed,
perfect symmetry, too polished, commercial look
"""

print("✅ Luna Vega persona + snapshot aesthetic boosters loaded")

# ============================================================================
# CELL 3: PROMPT LIBRARY
# ============================================================================
print("\n📝 CELL 3: PROMPT LIBRARY")
print("=" * 80)

PROMPTS = {
    "portrait": [
        f"{LUNA_BASE}, casual selfie portrait, phone camera, natural lighting, bedroom background, relaxed smile, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, golden hour portrait, outdoor park, warm sunlight, wind blowing hair, candid moment, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, coffee shop portrait, natural window light, laptop in background, focused expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, mirror selfie, bathroom lighting, casual outfit, everyday look, authentic moment, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, street portrait, urban background, natural daylight, confident gaze, documentary style, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, gym selfie post-workout, athletic wear, sweat on skin, determined expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, sunset portrait, beach background, warm golden light, flowing hair, peaceful expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, office portrait, desk setting, professional casual, natural window light, confident pose, {REALISM_BOOSTERS}",
    ],
    
    "lifestyle": [
        f"{LUNA_BASE}, cafe lifestyle shot, holding coffee cup, candid laugh, natural ambient light, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, beach walk at sunset, flowing dress, ocean waves, golden hour, spontaneous moment, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, working from home, laptop on couch, natural daylight, focused productive mood, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, yoga morning routine, sunrise, mountain view, athletic wear, peaceful meditation, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, cooking at home, kitchen scene, fresh ingredients, smiling naturally, {REALISM_BOOSTERS}",
    ],
    
    "modeling": [
        f"{LUNA_BASE}, street style fashion, urban backdrop, trendy outfit, walking confidently, candid shot, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, beach swimsuit photo, natural sunlight, ocean background, relaxed pose, vacation vibes, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, casual lingerie shot, bedroom setting, morning light through window, natural intimate, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, fitness modeling, gym setting, workout in progress, sweat, determined expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, everyday fashion, city street, layered outfit, confident stride, documentary style, {REALISM_BOOSTERS}",
    ],
    
    "tech_business": [
        f"{LUNA_BASE}, tech meetup speaker, stage microphone, audience blurred, natural event lighting, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, startup office candid, whiteboard brainstorming, casual attire, collaborative moment, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, podcast recording, headphones on, mid-conversation, studio setting, engaged expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, late night coding, multiple monitors, dark room screen glow, focused developer, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, business meeting, conference table, presenting ideas, natural office lighting, {REALISM_BOOSTERS}",
    ],
    
    "romantic_intimate": [
        f"{LUNA_BASE}, romantic dinner date, candlelight, wine glass, intimate restaurant, warm atmosphere, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, lazy Sunday morning, bed setting, silk pajamas, tousled hair, soft window light, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, spa self-care day, bubble bath, rose petals, candles, relaxing pampering moment, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, boudoir natural light, lace lingerie, chaise lounge, dramatic shadows, sensual confident, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, evening balcony view, city lights background, cocktail dress, wine, romantic mood, {REALISM_BOOSTERS}",
    ],
    
    "travel_adventure": [
        f"{LUNA_BASE}, tourist sightseeing, ancient ruins, summer outfit, camera in hand, wanderlust adventure, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, hiking trail, mountain viewpoint, outdoor gear, breathtaking scenery, active lifestyle, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Greek island vacation, white buildings, blue domes, Mediterranean sea, sunny day, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, desert adventure, sand dunes, sunglasses, adventurous excursion, exotic location, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, winter travel, snow landscape, warm coat, magical scenery, cold weather adventure, {REALISM_BOOSTERS}",
    ],
}

total_prompts = sum(len(p) for p in PROMPTS.values())
print(f"📊 Loaded {total_prompts} prompts across {len(PROMPTS)} categories")

# ============================================================================
# CELL 4: GENERATE ALL IMAGES
# ============================================================================
print("\n🚀 CELL 4: STARTING GENERATION")
print("=" * 80)
print(f"⏳ Generating {total_prompts} images with SDXL Turbo + RealVisXL LoRA...")
print(f"   Estimated time: ~15-20 minutes")
print(f"   Please wait...\n")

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
                negative_prompt=NEGATIVE_PROMPT,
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
zip_name = f"luna_vega_sdxl_turbo_lora_{timestamp}.zip"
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
print(f"\n💜 LUNA VEGA (SDXL TURBO + LORA) READY! 🚀")
print("=" * 80)

# Cleanup
import shutil
if os.path.exists(OFFLOAD_DIR):
    shutil.rmtree(OFFLOAD_DIR)
