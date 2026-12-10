# ============================================================================
# LUNA VEGA - Z-IMAGE-TURBO LoRA PREPARATION (100 IMAGES)
# Balanced dataset: 50 portraits + 50 full-body shots
# Guidance scale: 0.3 (test winner)
# Purpose: Generate diverse dataset for high-quality LoRA training
# Time: ~1.5-2 hours for 100 images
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
OUTPUT_DIR = "/kaggle/working/luna_vega_lora_prep_100"

# WINNING SETTINGS FROM TEST
GUIDANCE_SCALE = 0.3  # ← Your test winner!
NUM_INFERENCE_STEPS = 9
RESOLUTION = 1024
SEED_BASE = 42

print("🚀 LUNA VEGA - LoRA PREPARATION (100 IMAGES)")
print("=" * 80)
print(f"   Model: {MODEL_ID}")
print(f"   Guidance Scale: {GUIDANCE_SCALE} (TEST WINNER)")
print(f"   Steps: {NUM_INFERENCE_STEPS}")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"   Target: 100 images (50 portrait + 50 full-body)")
print(f"   Purpose: High-quality LoRA training dataset")
print(f"   Estimated time: ~1.5-2 hours")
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
    print(f"   Ready to generate 100 images at {RESOLUTION}x{RESOLUTION}")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    raise

# ============================================================================
# CELL 2: LUNA VEGA PERSONA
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
freckles, fine lines, natural redness, unretouched, 
authentic documentary style, realistic lighting, natural shadows,
film grain, no plastic skin, no airbrushing, no cartoon look,
grounded realistic look, no AI glow, no dreamy effect
"""

print("✅ Luna Vega persona + realism boosters loaded")

# ============================================================================
# CELL 3: PORTRAIT PROMPTS (50 IMAGES)
# Focus: Faces, headshots, upper body for facial consistency
# ============================================================================
print("\n📝 CELL 3: LOADING PORTRAIT PROMPTS (50 IMAGES)")
print("=" * 80)

PORTRAIT_PROMPTS = [
    f"{LUNA_BASE}, professional headshot portrait, studio softbox lighting, neutral gray background, direct eye contact, subtle closed-mouth smile, confident expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, close-up portrait, golden hour sunlight, warm glow, outdoor natural setting, soft breeze blowing hair, dreamy expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, dramatic portrait, Rembrandt lighting, chiaroscuro effect, dark moody background, intense gaze, mysterious atmosphere, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, natural makeup look, fresh faced, morning light through window, bedroom setting, casual intimate vibe, soft smile, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, glamorous portrait, red lipstick, smoky eye makeup, evening gown, elegant updo hairstyle, sophisticated luxury, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, athletic portrait, sportswear outfit, gym setting, determined expression, sweat on skin, post-workout glow, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, artistic portrait, silhouette against sunset, profile view, wind-swept hair, dramatic sky, fine art photography, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, corporate business portrait, professional blazer, office environment, confident power pose, executive presence, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, casual selfie portrait, phone camera angle, natural lighting, bedroom background, relaxed genuine smile, everyday authentic, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, vintage film portrait, Kodak Portra aesthetic, warm tones, slight film grain, nostalgic mood, timeless classic, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, editorial fashion portrait, vogue magazine style, dramatic lighting, bold makeup, avant-garde styling, high-end fashion, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, environmental portrait, urban street background, city life context, confident stride, metropolitan aesthetic, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, black and white portrait, monochrome photography, dramatic contrast, timeless elegance, classic Hollywood glamour, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, bokeh portrait, shallow depth of field, creamy background blur, sharp focus on eyes, professional portrait, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, natural light portrait, window light, soft diffused illumination, gentle shadows, serene peaceful expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, high-key portrait, bright lighting, minimal shadows, clean fresh look, commercial beauty photography, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, low-key portrait, dramatic shadows, moody atmosphere, mysterious vibe, artistic chiaroscuro, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, beach portrait, ocean waves background, salt-kissed hair, natural sun-kissed glow, carefree summer vibes, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, rooftop portrait, city skyline at dusk, urban sophistication, confident gaze, modern metropolitan, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, garden portrait, blooming flowers background, spring freshness, soft romantic lighting, feminine grace, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, coffee shop portrait, cozy cafe ambiance, warm ambient lighting, casual chic outfit, relaxed weekend, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, library portrait, bookshelf background, intellectual atmosphere, thoughtful expression, academic aesthetic, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, concert venue portrait, stage lighting, dynamic colorful illumination, energetic vibe, music festival, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, minimalist portrait, solid color background, clean simple composition, focus on facial features, modern minimalist, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, industrial portrait, warehouse setting, raw urban backdrop, edgy attitude, contemporary street style, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, luxury hotel portrait, elegant interior, sophisticated ambiance, upscale lifestyle, premium aesthetic, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, yoga studio portrait, meditation pose, peaceful serene expression, natural light, wellness lifestyle, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, artist studio portrait, paint splatters, creative chaos, artistic temperament, bohemian aesthetic, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, night portrait, city lights bokeh, urban nightlife, glamorous evening look, cocktail attire, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, winter portrait, snowflake background, cold weather aesthetic, warm coat scarf, cozy winter vibes, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, autumn portrait, fall foliage background, warm earth tones, sweater weather, cozy seasonal, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, spring portrait, cherry blossoms, pastel colors, fresh renewal, optimistic bright expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, summer portrait, bright sunshine, vibrant colors, energetic joyful expression, peak season glow, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, rainy day portrait, wet hair, droplets on skin, moody atmospheric lighting, emotional depth, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, foggy morning portrait, misty background, ethereal mysterious vibe, soft diffused light, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, desert portrait, sand dunes background, warm golden tones, adventurous spirit, exotic location, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, mountain portrait, alpine peaks background, crisp clear air, determined ambitious expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, forest portrait, tall trees canopy, dappled sunlight, natural woodland aesthetic, grounded serene, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, lakeside portrait, calm water reflection, peaceful tranquility, mirror-like surface, meditative mood, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, river portrait, flowing water background, dynamic movement, refreshing energy, vital alive expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, waterfall portrait, cascading water mist, powerful natural force, awe-inspiring backdrop, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, canyon portrait, red rock formations, dramatic geological features, adventurous explorer vibe, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, meadow portrait, wildflowers grassland, freedom open space, joyful carefree expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, vineyard portrait, grape vines rows, rustic countryside, wine country aesthetic, sophisticated rural, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, castle portrait, historic architecture, medieval stone walls, regal elegant posture, timeless beauty, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, bridge portrait, architectural structure, urban engineering, modern cityscape context, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, tunnel portrait, leading lines perspective, dramatic vanishing point, cinematic composition, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, staircase portrait, ascending descending lines, dynamic geometry, architectural interest, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, doorway portrait, framed entrance, threshold metaphor, inviting welcoming expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, window portrait, looking through glass, contemplative introspective mood, natural frame composition, {REALISM_BOOSTERS}",
]

print(f"✅ Loaded {len(PORTRAIT_PROMPTS)} portrait prompts")
print(f"   Focus: Facial consistency, varied lighting, diverse backgrounds")

# ============================================================================
# CELL 4: FULL-BODY PROMPTS (50 IMAGES)
# Focus: Entire body visible, proportions, poses, action shots
# ============================================================================
print("\n📝 CELL 4: LOADING FULL-BODY PROMPTS (50 IMAGES)")
print("=" * 80)

FULLBODY_PROMPTS = [
    f"{LUNA_BASE}, full body shot, head to toe, standing pose, entire body visible, studio lighting, neutral background, confident stance, hands on hips, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, walking toward camera, entire figure in frame, street style, urban background, confident stride, dynamic movement, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, sitting cross-legged on floor, yoga pose, entire body visible, athletic wear, flexible posture, peaceful expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, jumping mid-air, entire body captured, dynamic action shot, joyful exuberant expression, frozen motion, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, dancing twirl, flowing dress, entire figure in frame, movement blur, graceful elegant pose, spinning motion, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, beach volleyball spike, athletic full body motion, entire figure visible, sportswear, competitive intensity, action shot, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, running on beach, entire body in frame, ocean waves background, athletic movement, determined expression, fitness goal, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, hiking mountain trail, entire figure visible, backpack gear, outdoor adventure attire, breathtaking landscape backdrop, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, swimming pool dive, entire body airborne, athletic form, swimwear, dynamic underwater entry, splash frozen, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, cycling position, entire figure on bicycle, athletic gear, helmet, active lifestyle, focused determined expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, tennis serve motion, entire body extended, athletic sportswear, racket in hand, competitive intensity, action freeze, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, basketball jump shot, entire figure airborne, sports jersey, ball in hand, athletic prowess, focused gaze, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, soccer kick motion, entire leg extended, athletic uniform, ball contact moment, dynamic sports action, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, gymnastics floor routine, entire body arched, leotard, flexibility demonstration, graceful athletic form, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, martial arts kick, entire leg high extension, dojo setting, martial arts uniform, disciplined focused expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, rock climbing pose, entire body stretched, climbing gear, bouldering wall background, strength determination, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, surfing stance, entire body on surfboard, ocean waves, swimwear, balanced poised posture, coastal lifestyle, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, skiing downhill position, entire figure in ski gear, snowy mountain slope, winter sports action, exhilarated expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, snowboarding trick, entire body airborne, winter sports gear, mountain backdrop, extreme sports action, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, ice skating glide, entire figure on ice, elegant skating dress, rink background, graceful fluid movement, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, horseback riding, entire body on horse, equestrian attire, stable background, confident rider posture, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, golf swing follow-through, entire body rotated, golf attire, course background, focused concentration, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, baseball pitch motion, entire body twisted, baseball uniform, diamond background, athletic throwing motion, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, boxing stance, entire figure ready, boxing gloves, ring background, fighter intensity, defensive posture, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, fencing lunge, entire body extended, fencing uniform mask, sword extended, precise athletic form, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, ballet arabesque, entire body extended, tutu costume, dance studio, classical grace, pointed toes, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, contemporary dance leap, entire body airborne, modern dance attire, studio setting, expressive emotional movement, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, hip hop dance pose, entire body angled, street wear, urban background, rhythmic confident stance, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, runway model walk, entire figure striding, designer gown, catwalk spotlight, confident professional pose, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, photoshoot pose, entire body angled, fashion editorial, studio lighting, hand on hip, leg extended, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, bikini beach pose, entire figure visible, tropical beach, ocean backdrop, confident summer vibes, vacation mode, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, lingerie boudoir, entire body on chaise, silk sheets, soft romantic lighting, sensual confident pose, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, evening gown gala, entire figure visible, red carpet event, paparazzi flashes, glamorous celebrity pose, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, business suit power stance, entire body visible, corporate office, confident executive posture, leadership presence, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, casual street style, entire figure in frame, urban sidewalk, trendy layered outfit, hands in pockets, relaxed cool, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, bohemian festival look, entire body visible, flowy maxi dress, flower crown, free-spirited pose, arms raised, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, gothic alternative style, entire figure visible, dark clothing, dramatic makeup, moody industrial background, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, preppy collegiate style, entire body visible, polo shirt khakis, campus background, cheerful all-American vibe, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, punk rock aesthetic, entire figure visible, leather jacket studs, mohawk or colored hair, rebellious attitude, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, vintage 1950s pinup, entire body visible, polka dot dress, retro styling, playful classic pose, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, futuristic sci-fi, entire figure visible, metallic costume, neon lighting, cyberpunk aesthetic, otherworldly pose, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, fantasy elf costume, entire body visible, forest setting, pointed ears prop, magical ethereal vibe, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, superhero costume, entire figure heroic pose, cape flowing, city skyline, powerful confident stance, savior vibe, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, steampunk attire, entire body visible, brass goggles gears, Victorian industrial aesthetic, inventor pose, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, yoga warrior pose, entire figure visible, yoga mat, studio setting, strong stable stance, focused mindful expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, meditation lotus position, entire body seated, cushion, peaceful serene expression, hands in mudra, spiritual calm, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, stretching routine, entire body extended, gym setting, athletic wear, flexibility demonstration, warm-up pose, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, weightlifting deadlift, entire figure visible, barbell in hand, gym environment, strength exertion expression, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body shot, pilates reformer exercise, entire body engaged, studio equipment, controlled precise movement, core strength focus, {REALISM_BOOSTERS}",
    f"{LUNA_BASE}, full body portrait, hiking summit achievement, entire figure visible, mountain peak backdrop, arms raised victory, triumphant exhausted happy, {REALISM_BOOSTERS}",
]

print(f"✅ Loaded {len(FULLBODY_PROMPTS)} full-body prompts")
print(f"   Focus: Full body visibility, proportions, diverse poses, action shots")

# Combine all prompts
ALL_PROMPTS = {
    "portrait": PORTRAIT_PROMPTS,
    "fullbody": FULLBODY_PROMPTS,
}

total_prompts = sum(len(p) for p in ALL_PROMPTS.values())
print(f"\n📊 TOTAL: {total_prompts} prompts loaded")
print(f"   • Portrait: {len(PORTRAIT_PROMPTS)} images")
print(f"   • Full-body: {len(FULLBODY_PROMPTS)} images")
print(f"\n🎯 Perfect balance for LoRA training!")

# ============================================================================
# CELL 5: GENERATE ALL IMAGES
# ============================================================================
print("\n🚀 CELL 5: STARTING GENERATION")
print("=" * 80)
print(f"\n⏳ Generating {total_prompts} images with Z-Image-Turbo...")
print(f"   Guidance: {GUIDANCE_SCALE} (test winner)")
print(f"   Steps: {NUM_INFERENCE_STEPS}")
print(f"   Resolution: {RESOLUTION}x{RESOLUTION}")
print(f"\n⏱️  ESTIMATED TIME:")
print(f"   ~50 seconds per image")
print(f"   Total: ~{(total_prompts * 50) / 60:.0f} minutes ({(total_prompts * 50) / 3600:.1f} hours)")
print(f"\n💡 These 100 images will be used to train LoRA.")
print(f"   Quality and diversity are critical!")
print(f"   Keep browser tab active during generation.\n")

generated_count = 0
failed_count = 0
stats = {}

for category, prompts in ALL_PROMPTS.items():
    cat_dir = f"{OUTPUT_DIR}/{category}"
    os.makedirs(cat_dir, exist_ok=True)
    
    print(f"\n{'='*70}")
    print(f"📸 GENERATING {category.upper()} ({len(prompts)} prompts)")
    print(f"{'='*70}")
    
    category_count = 0
    
    for i, prompt in enumerate(prompts):
        try:
            seed = SEED_BASE + generated_count
            generator = torch.Generator("cuda").manual_seed(seed)
            
            print(f"\n   [{generated_count + 1}/{total_prompts}] {prompt[:70]}...")
            
            image = pipe(
                prompt=prompt,
                height=RESOLUTION,
                width=RESOLUTION,
                num_inference_steps=NUM_INFERENCE_STEPS,
                guidance_scale=GUIDANCE_SCALE,
                generator=generator
            ).images[0]
            
            filename = f"{cat_dir}/luna_{category}_{i+1:03d}_s{seed}.png"
            image.save(filename, "PNG")
            
            generated_count += 1
            category_count += 1
            print(f"      ✅ #{generated_count} saved (seed: {seed})")
            
        except Exception as e:
            failed_count += 1
            print(f"      ❌ ERROR: {e}")
            continue
    
    stats[category] = category_count
    print(f"\n   ✅ Completed {category}: {category_count}/{len(prompts)} images")

print(f"\n{'='*80}")
print(f"🎉 GENERATION COMPLETE!")
print(f"{'='*80}")
print(f"\n📊 FINAL SUMMARY:")
for category, count in stats.items():
    print(f"   {category:20} {count:3} images")
print(f"\n   TOTAL GENERATED: {generated_count}")
print(f"   FAILED: {failed_count}")
print(f"   SUCCESS RATE: {(generated_count / (generated_count + failed_count) * 100):.1f}%")
print(f"\n💾 LOCATION: {OUTPUT_DIR}/")
print(f"\n🎯 NEXT STEP: Use these {generated_count} images to train LoRA!")
print(f"   Dataset is balanced: portraits + full-body shots")
print(f"   Perfect for consistent character training!")

# ============================================================================
# CELL 6: CREATE DOWNLOAD PACKAGE
# ============================================================================
print("\n📦 CELL 6: CREATING DOWNLOAD PACKAGE")
print("=" * 80)

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
zip_name = f"luna_vega_lora_prep_100_{timestamp}.zip"
zip_path = f"/kaggle/working/{zip_name}"

print(f"\n⏳ Creating ZIP archive...")
print(f"   This may take 1-2 minutes for {generated_count} images...")

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
    for root, dirs, files_list in os.walk(OUTPUT_DIR):
        for file in files_list:
            if file.endswith('.png'):
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, OUTPUT_DIR)
                zipf.write(file_path, arcname)

file_size_mb = os.path.getsize(zip_path) / (1024 * 1024)
print(f"\n✅ ZIP created successfully!")
print(f"   File: {zip_path}")
print(f"   Size: {file_size_mb:.1f} MB")
print(f"   Contains: {generated_count} images organized by category")
print(f"\n📂 STRUCTURE:")
print(f"   /portrait/ ({stats.get('portrait', 0)} images)")
print(f"   /fullbody/ ({stats.get('fullbody', 0)} images)")

print(f"\n🚀 CLICK THE LINK BELOW TO DOWNLOAD:")
display(FileLink(zip_name))

print(f"\n💾 EXTRACTION INSTRUCTIONS:")
print(f"   1. Download the ZIP file")
print(f"   2. Extract to: /home/medy/Documents/apos-agent/content/")
print(f"   3. Use these images for LoRA training")
print(f"\n🎉 LoRA TRAINING DATASET READY!")
print(f"   Total images: {generated_count}")
print(f"   Balanced dataset: portraits + full-body")
print(f"   Guidance scale: {GUIDANCE_SCALE} (test winner)")
print(f"\n📋 NEXT STEPS FOR LoRA TRAINING:")
print(f"   1. Review all {generated_count} images")
print(f"   2. Select best 30-40 images (mix of portrait + full-body)")
print(f"   3. Prepare training script with these images")
print(f"   4. Train LoRA (60-90 minutes)")
print(f"   5. Test LoRA with sample prompts")
print(f"   6. Generate 150+ images with trained LoRA")
print("=" * 80)

# Cleanup offload folder
import shutil
if os.path.exists(OFFLOAD_DIR):
    print(f"\n🧹 Cleaning up offload folder...")
    shutil.rmtree(OFFLOAD_DIR)
    print(f"   ✅ Offload folder removed")

print(f"\n💜 LUNA VEGA LoRA PREPARATION COMPLETE! 🚀")
print("=" * 80)
