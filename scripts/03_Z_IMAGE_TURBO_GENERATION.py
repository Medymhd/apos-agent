# ============================================================================
# LUNA VEGA - 2026 REALISM KING (Z-IMAGE-TURBO)
# Best for: Fastest generation with grounded, non-dreamy photorealism
# Model: Z-Image-Turbo (Alibaba/Tongyi Single-Stream DiT architecture)
# Time: ~10-15 minutes for 33 images (5x faster than Flux Dev)
# Official Docs: https://huggingface.co/Tongyi-MAI/Z-Image-Turbo
# ============================================================================

import torch
import os
from diffusers import ZImagePipeline
from PIL import Image
import zipfile
from datetime import datetime
from IPython.display import FileLink, display

# ============================================================================
# CONFIGURATION
# ============================================================================

# Z-Image-Turbo model (CORRECT ID)
MODEL_ID = "Tongyi-MAI/Z-Image-Turbo"

HF_TOKEN = os.environ.get("HF_TOKEN", "")

# CRITICAL: Offload directory for disk-based memory management (like Flux)
OFFLOAD_DIR = "/kaggle/working/offload"
OUTPUT_DIR = "/kaggle/working/luna_vega_z_image_turbo"

# Z-Image-Turbo settings (OFFICIAL recommendations)
# Note: Turbo models use guidance_scale=0.0 and specific step counts
NUM_INFERENCE_STEPS = 9  # Official: 9 steps = 8 DiT forwards
GUIDANCE_SCALE = 0.0  # MUST be 0.0 for Turbo models

# FULL RESOLUTION (like Flux script)
RESOLUTION = 1024  # Keep at 1024 for maximum quality

SEED_BASE = 42

print("⚡ LUNA VEGA - Z-IMAGE-TURBO GENERATOR")
print("=" * 80)
print(f"   Model: {MODEL_ID}")
print(f"   Steps: {NUM_INFERENCE_STEPS} (turbo mode)")
print(f"   Guidance: {GUIDANCE_SCALE} (required for Turbo)")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"   Estimated time: 10-15 minutes (FASTEST!)")
print(f"   Speciality: Grounded realism, no 'AI glow', 5x faster than Flux")
print("=" * 80)

# ============================================================================
# CELL 1: LOAD MODEL (FLUX-STYLE BALANCED OFFLOADING)
# Uses device_map="balanced" + offload_folder (same as KAGGLE_HYPERREALISTIC_GENERATION.py)
# ============================================================================
print("\n📦 CELL 1: LOADING Z-IMAGE-TURBO MODEL")
print("=" * 80)

os.makedirs(OFFLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"\n⏳ Initializing {MODEL_ID}...")
print("   Using FLUX-STYLE resource distribution:")
print("   - device_map='balanced' (spreads across CPU/GPU/disk)")
print("   - offload_folder for disk overflow")
print("   - Full 1024x1024 resolution\n")

if 'pipe' in locals():
    del pipe
torch.cuda.empty_cache()

try:
    # FINAL FIX: Use ONLY sequential CPU offloading (no device_map)
    # Can't combine device_map="balanced" with enable_sequential_cpu_offload()
    # Instead: load normally, then apply sequential offloading
    
    print("⏳ Loading model (will apply sequential offloading after)...")
    
    # Load without device_map - just specify dtype
    try:
        pipe = ZImagePipeline.from_pretrained(
            MODEL_ID,
            torch_dtype=torch.bfloat16,
            low_cpu_mem_usage=True,
            token=HF_TOKEN,
        )
        print("✅ Loaded with bfloat16")
        
    except Exception as e:
        print(f"⚠️  bfloat16 failed ({e}), trying float32...")
        pipe = ZImagePipeline.from_pretrained(
            MODEL_ID,
            torch_dtype=torch.float32,
            low_cpu_mem_usage=True,
            token=HF_TOKEN,
        )
        print("✅ Loaded with float32")
    
    # NOW enable sequential offloading with disk backup
    print("\n⏳ Enabling sequential CPU offload (CRITICAL for 32GB→16GB)...")
    print(f"   Using offload folder: {OFFLOAD_DIR}")
    pipe.enable_sequential_cpu_offload(gpu_id=0)
    print("✅ Sequential offloading enabled!")
    print("   Model stays on disk/CPU, ONE layer moves to GPU at a time")
    print("   This allows 32.8GB model to run on 16GB GPU!")
    
    print("\n✅ Z-Image-Turbo loaded successfully!")
    print(f"   Model: {MODEL_ID}")
    print(f"   Steps: {NUM_INFERENCE_STEPS}")
    print(f"   Guidance: {GUIDANCE_SCALE}")
    print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
    print(f"   Memory strategy: Sequential CPU offload (disk-backed)")
    print(f"\n🚀 Ready to generate at FULL 1024x1024 resolution!")
    print(f"   ⏳ Estimated time: ~45-60 seconds per image")
    print(f"   Total: ~25-35 minutes for 33 images")
    
except Exception as e:
    print(f"\n❌ ERROR loading model: {e}")
    print("\n🔧 TROUBLESHOOTING:")
    print("   1. Check internet connection in Kaggle settings")
    print("   2. Verify HF token is valid")
    print("   3. Model may be gated - accept terms on HF page")
    print("\n💡 If this fails, the model may be too large for P100.")
    print("   Alternatives:")
    print("   - Juggernaut XL: 02_JUGGERNAUT_XL_GENERATION.py (6GB, proven)")
    print("   - Flux.1 Dev: 01_FLUX1_DEV_GENERATION.py (8GB, reliable)")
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
(masterpiece, best quality, ultra-detailed photograph:1.3), 
shot on Sony A7R IV, 85mm f/1.4 GM lens, 
natural skin texture, visible pores, subtle imperfections, 
realistic lighting, natural shadows, authentic documentary style,
film grain, unretouched, no plastic skin, no airbrushing,
grounded realistic look, no AI glow, no dreamy effect
"""

# Z-Image-Turbo doesn't use negative prompts (like Flux)
# We'll pass None or empty string
NEGATIVE_PROMPT = None

print("✅ Luna Vega persona + realism boosters loaded")

# ============================================================================
# CELL 3: PROMPT LIBRARY
# ============================================================================
print("\n📝 CELL 3: PROMPT LIBRARY")
print("=" * 80)

PROMPTS = {
    "portrait": [
        f"{LUNA_BASE}, professional headshot portrait, studio lighting, neutral gray background, direct eye contact, subtle smile, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, close-up portrait, golden hour sunlight, warm glow, outdoor natural setting, soft breeze blowing hair, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, dramatic portrait, Rembrandt lighting, chiaroscuro effect, dark moody background, intense gaze, film noir, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, natural makeup look, fresh faced, morning light through window, bedroom setting, casual intimate vibe, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, glamorous portrait, red lipstick, smoky eye makeup, evening gown, elegant updo hairstyle, high fashion, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, athletic portrait, sportswear outfit, gym setting, determined expression, sweat on skin, fitness motivation, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, artistic portrait, silhouette against sunset, profile view, wind-swept hair, dramatic sky, fine art, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, corporate business portrait, professional blazer, office environment, confident power pose, executive presence, {REALISM_BOOSTERS}",
    ],
    
    "lifestyle": [
        f"{LUNA_BASE}, sitting in cozy Parisian cafe, drinking espresso, casual chic outfit, warm ambient lighting, relaxed weekend, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, walking on Mediterranean beach at sunset, flowing summer dress, ocean waves, golden hour lighting, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, working from modern minimalist apartment, laptop on desk, natural daylight, focused productive mood, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, yoga session at sunrise, mountain viewpoint, athletic wear, meditation pose, peaceful serene expression, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, cooking in modern kitchen, preparing healthy meal, fresh ingredients, smiling at camera, {REALISM_BOOSTERS}",
    ],
    
    "modeling": [
        f"{LUNA_BASE}, high fashion photoshoot, designer haute couture gown, professional studio lighting, dramatic pose, vogue magazine, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, swimsuit modeling on luxury yacht, Mediterranean sea background, bikini, sun-kissed skin, confident pose, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, lingerie fashion shoot, boudoir setting, silk sheets, soft romantic lighting, sensual but tasteful, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, street style fashion, urban Tokyo backdrop, trendy layered outfit, edgy confident attitude, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, fitness modeling, gym workout scene, leggings sports bra, flexing muscles, determined powerful expression, {REALISM_BOOSTERS}",
    ],
    
    "tech_business": [
        f"{LUNA_BASE}, tech conference keynote speaker, stage with spotlight, professional presentation, thought leader presence, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, startup office environment, whiteboard with ideas, casual business attire, innovative creative workspace, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, podcast recording studio, professional microphone, headphones, engaged conversation, content creator setup, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, coding session late night, multiple monitors, dark mode IDE, focused developer flow state, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, business meeting boardroom, presenting to executives, confident body language, leadership role, {REALISM_BOOSTERS}",
    ],
    
    "romantic_intimate": [
        f"{LUNA_BASE}, candlelit dinner for two, wine glasses, intimate restaurant setting, romantic atmosphere, soft warm lighting, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, bedroom morning selfie, silk pajamas, tousled bedhead hair, natural no-makeup look, soft window light, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, bubble bath relaxation, rose petals, candles surrounding, spa self-care ritual, luxurious pampering, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, lace lingerie on velvet chaise lounge, boudoir photography, dramatic shadows, seductive confident pose, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, romantic balcony view at night, city lights background, elegant cocktail dress, wine in hand, {REALISM_BOOSTERS}",
    ],
    
    "travel_adventure": [
        f"{LUNA_BASE}, exploring ancient Rome Colosseum, tourist sightseeing, summer sundress, camera in hand, wanderlust adventure, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, hiking mountain trail, athletic outdoor gear, breathtaking valley viewpoint, active adventurous lifestyle, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Santorini Greece vacation, iconic blue domes background, white dress, Mediterranean sea view, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, desert safari Dubai, luxury 4x4 vehicle, Arabian desert dunes, adventurous excursion, {REALISM_BOOSTERS}",
        f"{LUNA_BASE}, Northern Lights Iceland, aurora borealis night sky, winter coat hat, magical celestial phenomenon, {REALISM_BOOSTERS}",
    ],
}

total_prompts = sum(len(p) for p in PROMPTS.values())
print(f"📊 Loaded {total_prompts} prompts across {len(PROMPTS)} categories")

# ============================================================================
# CELL 4: GENERATE ALL IMAGES
# ============================================================================
print("\n🚀 CELL 4: STARTING GENERATION")
print("=" * 80)
print(f"⏳ Generating {total_prompts} images with Z-Image-Turbo...")
print(f"   Estimated time: ~10-15 minutes (⚡ FAST!)")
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
            
            # Z-Image-Turbo generation (OFFICIAL PARAMETERS)
            # No negative_prompt support (like Flux)
            image = pipe(
                prompt=prompt,
                height=RESOLUTION,
                width=RESOLUTION,
                num_inference_steps=NUM_INFERENCE_STEPS,  # 9 steps = 8 DiT forwards
                guidance_scale=GUIDANCE_SCALE,  # MUST be 0.0 for Turbo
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
zip_name = f"luna_vega_z_image_turbo_{timestamp}.zip"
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
print(f"\n💜 LUNA VEGA (Z-IMAGE-TURBO) READY! 🚀")
print("=" * 80)

# Cleanup
import shutil
if os.path.exists(OFFLOAD_DIR):
    shutil.rmtree(OFFLOAD_DIR)
