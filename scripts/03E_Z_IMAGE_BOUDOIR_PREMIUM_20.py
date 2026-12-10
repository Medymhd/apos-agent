# ============================================================================
# LUNA VEGA - Z-IMAGE-TURBO BOUDOIR PREMIUM (20 IMAGES)
# Sensual, intimate, and suggestive content for OnlyFans/Fanvue
# Pushes boundaries while remaining platform-compliant
# Guidance scale: 0.3 (test winner)
# Time: ~20-30 minutes for 20 images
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
OUTPUT_DIR = "/kaggle/working/luna_vega_boudoir_premium"

# WINNING SETTINGS
GUIDANCE_SCALE = 0.3  # Test winner
NUM_INFERENCE_STEPS = 9
RESOLUTION = 1024
SEED_BASE = 100  # Different seed base for variety

print("💜 LUNA VEGA - BOUDOIR PREMIUM (20 IMAGES)")
print("=" * 80)
print(f"   Model: {MODEL_ID}")
print(f"   Guidance Scale: {GUIDANCE_SCALE}")
print(f"   Steps: {NUM_INFERENCE_STEPS}")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"   Target: 20 sensual/boudoir images")
print(f"   Use Case: OnlyFans/Fanvue premium content")
print(f"   Estimated time: ~20-30 minutes")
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
    print("⏳ Loading model (no device_map)...")
    pipe = ZImagePipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.bfloat16,
        low_cpu_mem_usage=True,
        token=HF_TOKEN,
    )
    print("✅ Loaded with bfloat16")
    
    print("\n⏳ Enabling sequential CPU offload...")
    pipe.enable_sequential_cpu_offload(gpu_id=0)
    print("✅ Sequential offloading enabled!")
    
    print(f"\n✅ Model loaded successfully!")
    print(f"   Ready to generate 20 premium images")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    raise

# ============================================================================
# CELL 2: LUNA VEGA PERSONA (Same consistency)
# ============================================================================
print("\n🎨 CELL 2: LUNA VEGA PERSONA")
print("=" * 80)

LUNA_BASE = """
luna_vega, stunningly beautiful 24-year-old woman, Mediterranean Spanish heritage,
oval face shape, large expressive hazel eyes (green-brown heterochromia), long thick eyelashes,
well-defined arched eyebrows (dark brown), straight refined nose, high prominent cheekbones,
full luscious lips (natural pink), defined cupid's bow, strong jawline,
smooth porcelain skin texture with natural pores,
long wavy dark brown hair (chestnut with auburn highlights),
athletic curvy feminine physique, toned arms, defined collarbones,
height 5'7" (170cm), elegant posture, confident gaze
"""

REALISM_BOOSTERS = """
(masterpiece, best quality, ultra-detailed photograph:1.3), 
shot on Sony A7R IV, 85mm f/1.4 GM lens, 
natural skin texture, visible pores, subtle imperfections, 
authentic documentary style, realistic lighting, natural shadows,
film grain, unretouched, no plastic skin, no airbrushing,
grounded realistic look, no AI glow, intimate atmosphere
"""

print("✅ Luna Vega persona + realism boosters loaded")

# ============================================================================
# CELL 3: BOUDOIR/PREMIUM PROMPTS (20 IMAGES)
# Sensual, suggestive, intimate - perfect for OnlyFans/Fanvue
# Pushes boundaries while remaining platform-compliant
# ============================================================================
print("\n📝 CELL 3: LOADING BOUDOIR PROMPTS (20 IMAGES)")
print("=" * 80)

BOUDOIR_PROMPTS = [
    f"{LUNA_BASE}, luxury lingerie set, black lace, sitting on silk sheets, boudoir photography, dramatic shadows, seductive confident pose, bedroom setting, soft romantic lighting, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, sheer babydoll nightgown, standing by window, morning light silhouette, translucent fabric, teasing glimpse, intimate morning mood, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, corset and garter belt, vintage burlesque style, fishnet stockings, high heels, dramatic studio lighting, confident power pose, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, wrapped in white bed sheet, falling off shoulder, bare back visible, morning after aesthetic, tousled hair, intimate vulnerable moment, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, lace bodysuit, plunging neckline, leaning forward, cleavage emphasis, bedroom mirror selfie, dim candlelight, seductive expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, silk robe slipping off, one shoulder bare, holding robe closed loosely, teasing reveal, luxurious bedroom setting, golden hour light, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, strappy harness lingerie, edgy BDSM-inspired, leather accents, dramatic chiaroscuro lighting, dominant confident gaze, artistic shadows, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, bubble bath with foam, shoulders and collarbones visible, rose petals, candles surrounding, spa self-care ritual, relaxing intimate atmosphere, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, backless dress, zipper halfway down, looking over shoulder, invitation in eyes, evening preparation, boudoir vanity mirror, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, crop top and low-rise shorts, midriff bare, lying on bed, legs crossed, casual intimate vibe, afternoon sunlight through blinds, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, wet hair, towel wrapped around body, just out of shower, bathroom steam, droplets on skin, fresh natural look, intimate private moment, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, lace bra visible under unbuttoned shirt, work-from-home aesthetic, laptop nearby, casual Friday vibe, playful wink, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, body chain jewelry, minimal coverage, artistic draping, golden hour beach sunset, ocean waves background, ethereal goddess vibe, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, oversized men's dress shirt, unbuttoned, wearing nothing underneath, morning light, bare legs visible, intimate boyfriend's shirt trope, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, mesh top, no bra, nipples隐约 visible through fabric, bold confident stance, nightclub lighting, daring fearless energy, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, reclining on chaise lounge, satin sheets, one leg bent, flowing sheer fabric, art nouveau inspired, dreamy romantic atmosphere, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, leather harness, thigh-high boots, gloves, dominatrix-inspired, dark moody studio, red accent lighting, powerful commanding presence, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, yoga pose, downward dog, leggings and sports bra, sweat-glistened skin, post-workout glow, gym locker room intimate, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, lying on stomach, propped on elbows, looking at camera over shoulder, barefoot, casual bedroom setting, soft focus, inviting expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, standing in doorway, backlit silhouette, curves outlined by light, mysterious shadow play, invitation to follow, cinematic composition, {REALISM_BOOSTERS}",
]

print(f"✅ Loaded {len(BOUDOIR_PROMPTS)} premium boudoir prompts")
print(f"   Categories: lingerie, silk sheets, bathtub, teasing reveals")
print(f"   Styles: romantic, edgy, vintage, modern, artistic")
print(f"   Perfect for: OnlyFans, Fanvue, premium subscriber content")

# ============================================================================
# CELL 4: GENERATE ALL IMAGES
# ============================================================================
print("\n🚀 CELL 4: STARTING GENERATION")
print("=" * 80)
print(f"\n⏳ Generating {len(BOUDOIR_PROMPTS)} boudoir images...")
print(f"   Guidance: {GUIDANCE_SCALE}")
print(f"   Steps: {NUM_INFERENCE_STEPS}")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"\n⏱️  ESTIMATED TIME:")
print(f"   ~50-60 seconds per image")
print(f"   Total: ~{(len(BOUDOIR_PROMPTS) * 55) / 60:.0f} minutes")
print(f"\n💡 These images are for PREMIUM subscriber content.")
print(f"   Keep browser tab active during generation.\n")

generated_count = 0
failed_count = 0

cat_dir = OUTPUT_DIR
os.makedirs(cat_dir, exist_ok=True)

for i, prompt in enumerate(BOUDOIR_PROMPTS):
    try:
        seed = SEED_BASE + generated_count
        generator = torch.Generator("cuda").manual_seed(seed)
        
        print(f"\n[{generated_count + 1}/{len(BOUDOIR_PROMPTS)}] {prompt[:70]}...")
        
        image = pipe(
            prompt=prompt,
            height=RESOLUTION,
            width=RESOLUTION,
            num_inference_steps=NUM_INFERENCE_STEPS,
            guidance_scale=GUIDANCE_SCALE,
            generator=generator
        ).images[0]
        
        filename = f"{cat_dir}/luna_boudoir_{i+1:03d}_s{seed}.png"
        image.save(filename, "PNG")
        
        generated_count += 1
        print(f"   ✅ #{generated_count} saved (seed: {seed})")
        
    except Exception as e:
        failed_count += 1
        print(f"   ❌ ERROR: {e}")
        continue

print(f"\n{'='*80}")
print(f"🎉 BOUDOIR GENERATION COMPLETE!")
print(f"{'='*80}")
print(f"\n📊 SUMMARY:")
print(f"   ✅ Generated: {generated_count} images")
print(f"   ❌ Failed: {failed_count}")
print(f"   Success Rate: {(generated_count / (generated_count + failed_count) * 100):.1f}%")
print(f"\n💾 LOCATION: {OUTPUT_DIR}/")
print(f"\n💜 PERFECT FOR:")
print(f"   • OnlyFans premium posts")
print(f"   • Fanvue subscriber exclusives")
print(f"   • PPV (pay-per-view) messages")
print(f"   • Tier 2/Tier 3 subscription content")
print(f"   • Custom content requests")

# ============================================================================
# CELL 5: CREATE DOWNLOAD PACKAGE
# ============================================================================
print("\n📦 CELL 5: CREATING DOWNLOAD PACKAGE")
print("=" * 80)

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
zip_name = f"luna_vega_boudoir_premium_{timestamp}.zip"
zip_path = f"/kaggle/working/{zip_name}"

print(f"\n⏳ Creating ZIP archive...")

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
    for filename in os.listdir(OUTPUT_DIR):
        if filename.endswith('.png'):
            filepath = os.path.join(OUTPUT_DIR, filename)
            zipf.write(filepath, filename)

file_size_mb = os.path.getsize(zip_path) / (1024 * 1024)
print(f"\n✅ ZIP created: {file_size_mb:.1f} MB")
print(f"   Contains: {generated_count} premium boudoir images")

print(f"\n🚀 CLICK THE LINK BELOW TO DOWNLOAD:")
display(FileLink(zip_name))

print(f"\n💾 EXTRACTION INSTRUCTIONS:")
print(f"   1. Download the ZIP file")
print(f"   2. Extract to: /home/medy/Documents/apos-agent/content/romantic_intimate/")
print(f"   3. Mark as PREMIUM content for subscribers only")

print(f"\n💰 MONETIZATION TIPS:")
print(f"   • Post teasers on Instagram/Twitter (crop strategically)")
print(f"   • Full images for paying subscribers only")
print(f"   • PPV messages: $5-15 per exclusive image")
print(f"   • Bundle into themed sets for higher price")
print(f"   • Custom requests: $50-200 depending on specificity")

print(f"\n🎉 LUNA VEGA PREMIUM CONTENT READY!")
print(f"   Total boudoir images: {generated_count}")
print(f"   Ready to monetize on OnlyFans & Fanvue!")
print("=" * 80)

# Cleanup
import shutil
if os.path.exists(OFFLOAD_DIR):
    print(f"\n🧹 Cleaning up offload folder...")
    shutil.rmtree(OFFLOAD_DIR)
    print(f"   ✅ Offload folder removed")

print(f"\n💜 LET'S MAKE SOME MONEY! 🚀")
print("=" * 80)
