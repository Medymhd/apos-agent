# ============================================================================
# LUNA VEGA - Z-IMAGE-TURBO GUIDANCE SCALE TEST
# Quick test: 6 images (2 per guidance scale: 0.0, 0.3, 0.5)
# Purpose: Determine optimal guidance scale before full 200-image generation
# Time: ~5-7 minutes total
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

MODEL_ID = "Tongyi-MAI/Z-Image-Turbo"
HF_TOKEN = os.environ.get("HF_TOKEN", "")
OFFLOAD_DIR = "/kaggle/working/offload"
OUTPUT_DIR = "/kaggle/working/luna_vega_guidance_test"

# Test these guidance scales
GUIDANCE_SCALES = [0.0, 0.3, 0.5]
IMAGES_PER_SCALE = 2  # Total: 6 images

# Fixed settings
NUM_INFERENCE_STEPS = 9
RESOLUTION = 1024
SEED_BASE = 42

print("⚡ LUNA VEGA - Z-IMAGE-TURBO GUIDANCE SCALE TEST")
print("=" * 80)
print(f"   Model: {MODEL_ID}")
print(f"   Guidance Scales: {GUIDANCE_SCALES}")
print(f"   Images per scale: {IMAGES_PER_SCALE}")
print(f"   Total images: {len(GUIDANCE_SCALES) * IMAGES_PER_SCALE}")
print(f"   Steps: {NUM_INFERENCE_STEPS}")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"   Estimated time: ~5-7 minutes")
print("=" * 80)

# ============================================================================
# CELL 1: LOAD MODEL
# ============================================================================
print("\n📦 CELL 1: LOADING MODEL")
print("=" * 80)

os.makedirs(OFFLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

print(f"\n⏳ Initializing {MODEL_ID}...")

if 'pipe' in locals():
    del pipe
torch.cuda.empty_cache()

try:
    # Load WITHOUT device_map, THEN apply sequential offloading
    print("⏳ Loading model (no device_map)...")
    pipe = ZImagePipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.bfloat16,
        low_cpu_mem_usage=True,
        token=HF_TOKEN,
    )
    print("✅ Loaded with bfloat16")
    
    # Apply sequential offloading
    print("\n⏳ Enabling sequential CPU offload...")
    pipe.enable_sequential_cpu_offload(gpu_id=0)
    print("✅ Sequential offloading enabled!")
    
    print(f"\n✅ Model loaded successfully!")
    print(f"   Ready to test guidance scales: {GUIDANCE_SCALES}")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    raise

# ============================================================================
# CELL 2: TEST PROMPTS
# ============================================================================
print("\n🎨 CELL 2: TEST PROMPTS")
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

# Two diverse prompts for testing
TEST_PROMPTS = [
    f"{LUNA_BASE}, professional headshot portrait, studio softbox lighting, neutral gray background, direct eye contact, subtle closed-mouth smile, confident expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, golden hour outdoor portrait, warm sunlight, natural park background, soft breeze blowing hair, relaxed genuine smile, candid lifestyle moment, {REALISM_BOOSTERS}",
]

print(f"✅ Loaded {len(TEST_PROMPTS)} test prompts:")
print(f"   1. Professional headshot (studio lighting)")
print(f"   2. Golden hour outdoor (natural lighting)")

# ============================================================================
# CELL 3: GENERATE TEST IMAGES
# ============================================================================
print("\n🚀 CELL 3: GENERATING TEST IMAGES")
print("=" * 80)
print(f"\n⏳ Generating {len(GUIDANCE_SCALES) * IMAGES_PER_SCALE} images...")
print(f"   Testing guidance scales: {GUIDANCE_SCALES}")
print(f"   This will take ~5-7 minutes...\n")

generated_count = 0

for guidance_scale in GUIDANCE_SCALES:
    print(f"\n{'='*60}")
    print(f"📊 TESTING GUIDANCE SCALE: {guidance_scale}")
    print(f"{'='*60}")
    
    for i, prompt in enumerate(TEST_PROMPTS):
        try:
            seed = SEED_BASE + generated_count
            generator = torch.Generator("cuda").manual_seed(seed)
            
            print(f"\n   [{generated_count + 1}/{len(GUIDANCE_SCALES) * IMAGES_PER_SCALE}] Generating...")
            print(f"       Prompt: {['Headshot', 'Golden Hour'][i]}")
            print(f"       Seed: {seed}")
            
            # Generate image
            image = pipe(
                prompt=prompt,
                height=RESOLUTION,
                width=RESOLUTION,
                num_inference_steps=NUM_INFERENCE_STEPS,
                guidance_scale=guidance_scale,
                generator=generator
            ).images[0]
            
            # Save with descriptive filename
            prompt_type = ["headshot", "golden_hour"][i]
            filename = f"{OUTPUT_DIR}/guidance_{guidance_scale}_{prompt_type}_s{seed}.png"
            image.save(filename, "PNG")
            
            generated_count += 1
            print(f"       ✅ Saved: {filename}")
            
        except Exception as e:
            print(f"       ❌ ERROR: {e}")
            continue

print(f"\n{'='*80}")
print(f"🎉 TEST GENERATION COMPLETE!")
print(f"{'='*80}")
print(f"\n📊 SUMMARY:")
print(f"   ✅ Generated: {generated_count} images")
print(f"   📂 Location: {OUTPUT_DIR}/")
print(f"\n📋 FILES CREATED:")

for filename in sorted(os.listdir(OUTPUT_DIR)):
    filepath = os.path.join(OUTPUT_DIR, filename)
    size_kb = os.path.getsize(filepath) / 1024
    print(f"   • {filename} ({size_kb:.0f} KB)")

# ============================================================================
# CELL 4: CREATE COMPARISON ZIP
# ============================================================================
print("\n📦 CELL 4: CREATING DOWNLOAD PACKAGE")
print("=" * 80)

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
zip_name = f"luna_vega_guidance_test_{timestamp}.zip"
zip_path = f"/kaggle/working/{zip_name}"

print(f"\n⏳ Creating ZIP archive...")

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for filename in os.listdir(OUTPUT_DIR):
        if filename.endswith('.png'):
            filepath = os.path.join(OUTPUT_DIR, filename)
            zipf.write(filepath, filename)

file_size_mb = os.path.getsize(zip_path) / (1024 * 1024)
print(f"✅ ZIP created: {file_size_mb:.1f} MB")

print(f"\n🚀 CLICK THE LINK BELOW TO DOWNLOAD:")
display(FileLink(zip_name))

print(f"\n💡 HOW TO EVALUATE:")
print(f"   1. Download the ZIP")
print(f"   2. Extract and view all 6 images")
print(f"   3. Compare side-by-side:")
print(f"      • Which guidance scale looks most natural?")
print(f"      • Which has best skin texture?")
print(f"      • Which has most realistic lighting?")
print(f"      • Which looks least 'AI-generated'?")
print(f"\n📊 DECISION GUIDE:")
print(f"   • If 0.0 looks best → Use current settings (fastest)")
print(f"   • If 0.3 looks better → Update script to guidance_scale=0.3")
print(f"   • If 0.5 looks best → Update script to guidance_scale=0.5")
print(f"\n🎯 Once decided, run the full 200-image generation script!")
print("=" * 80)

# Cleanup
import shutil
if os.path.exists(OFFLOAD_DIR):
    shutil.rmtree(OFFLOAD_DIR)
