# ============================================================================
# LUNA VEGA CONTENT GENERATOR
# Uses trained LoRA to generate 150+ images across categories
# Run in Google Colab with GPU
# ============================================================================

# CELL 1: SETUP AND LOAD LORA
# ============================================================================
print("🌙 Luna Vega Content Generator")
print("=" * 70)

import os, requests, torch
from PIL import Image
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler
from huggingface_hub import hf_hub_download

# Check GPU
print(f"\n🔍 GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")
if not torch.cuda.is_available():
    print("❌ Switch to GPU runtime: Runtime → Change runtime type → GPU")
    exit(1)

# Load pipeline with LoRA
print("\n📦 Loading Stable Diffusion with Luna Vega LoRA...")

pipe = StableDiffusionPipeline.from_pretrained(
    "runwayml/stable-diffusion-v1-5",
    torch_dtype=torch.float16,
    safety_checker=None,
    requires_safety_checker=False
)

pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
pipe = pipe.to("cuda")

# Load your trained LoRA
LORA_PATH = "/content/luna_vega_v1.safetensors"  # Upload this file first
if os.path.exists(LORA_PATH):
    pipe.load_lora_weights(LORA_PATH)
    print(f"✅ LoRA loaded: {LORA_PATH}")
else:
    print(f"❌ LoRA not found! Upload luna_vega_v1.safetensors to /content/")
    print("   Use: from google.colab import files; files.upload()")

# Enable xformers for speed
try:
    pipe.enable_xformers_memory_efficient_attention()
    print("✅ xformers enabled (faster generation)")
except:
    print("⚠️ xformers not available (still works, just slower)")

print("\n✅ CELL 1 COMPLETE - Ready to generate!")
print("=" * 70)

# CELL 2: UPLOAD LORA AND SET OUTPUT FOLDER
# ============================================================================
from google.colab import files
from google.colab import drive

print("\n📁 Setting up output directories...")

# Create output folders
CATEGORIES = ["lifestyle", "modeling", "tech", "romantic", "professional", "linkedin"]
BASE_DIR = "/content/luna_content"

for cat in CATEGORIES:
    os.makedirs(f"{BASE_DIR}/{cat}", exist_ok=True)

print(f"✅ Created folders: {', '.join(CATEGORIES)}")

# Upload LoRA if not already there
LORA_PATH = "/content/luna_vega_v1.safetensors"
if not os.path.exists(LORA_PATH):
    print("\n📤 UPLOAD YOUR LORA FILE:")
    uploaded = files.upload()
    for filename in uploaded.keys():
        if filename.endswith(".safetensors"):
            import shutil
            shutil.move(filename, LORA_PATH)
            print(f"✅ Moved {filename} to /content/")
            
    # Reload LoRA
    pipe.load_lora_weights(LORA_PATH)
    print("✅ LoRA loaded successfully!")

print("\n✅ CELL 2 COMPLETE")
print("=" * 70)

# CELL 3: GENERATION FUNCTIONS
# ============================================================================
print("\n🎨 Generation functions loaded")

NEGATIVE_PROMPT = "ugly, deformed, noisy, blurry, low contrast, unrealistic, distorted, disfigured, bad anatomy, extra limbs, missing limbs, mutated hands, poorly drawn hands, poorly drawn face, mutation, cloned face, worst quality, low quality, watermark, signature, text, username, error"

def generate(prompt, negative=None, steps=30, guidance=7.0, lora_scale=0.8, seed=None):
    """Generate a single image with Luna Vega LoRA"""
    
    full_prompt = f"luna_vega, {prompt}, photorealistic, 8k uhd, high quality, detailed face, professional photography"
    
    if negative is None:
        negative = NEGATIVE_PROMPT
    
    generator = torch.Generator("cuda").manual_seed(seed) if seed else None
    
    image = pipe(
        prompt=full_prompt,
        negative_prompt=negative,
        num_inference_steps=steps,
        guidance_scale=guidance,
        generator=generator,
        cross_attention_kwargs={"scale": lora_scale}
    ).images[0]
    
    return image

def generate_batch(category, prompts, output_dir, per_prompt=4, seeds=None):
    """Generate multiple images for a category"""
    
    print(f"\n📸 Generating {category.upper()} images...")
    print(f"   Prompts: {len(prompts)}, Per prompt: {per_prompt}")
    
    generated = 0
    for i, prompt in enumerate(prompts):
        print(f"\n   [{i+1}/{len(prompts)}] {prompt[:60]}...")
        
        for j in range(per_prompt):
            seed = seeds[i*per_prompt + j] if seeds and len(seeds) > i*per_prompt + j else torch.randint(0, 2**32, (1,)).item()
            
            try:
                img = generate(prompt, steps=25, guidance=7.5, lora_scale=0.8, seed=seed)
                
                filename = f"{output_dir}/luna_{category}_{generated+1:03d}_s{seed}.png"
                img.save(filename)
                generated += 1
                
                print(f"      ✓ #{generated} (seed: {seed})")
                
            except Exception as e:
                print(f"      ❌ Error: {e}")
                continue
    
    print(f"\n✅ Generated {generated} images in {category}/")
    return generated

print("\n✅ CELL 3 COMPLETE")
print("=" * 70)

# CELL 4: PROMPT LIBRARY
# ============================================================================
print("\n📝 Loading prompt library...")

LIFESTYLE_PROMPTS = [
    "sitting in cozy cafe, drinking latte, warm lighting, casual sweater",
    "walking on beach at sunset, flowing dress, golden hour",
    "working on laptop in modern office, business casual, city view",
    "relaxing on luxury sofa, reading book, elegant home interior",
    "shopping in boutique, holding shopping bags, fashionable outfit",
    "yoga pose in bright studio, athletic wear, peaceful expression",
    "cooking in modern kitchen, apron, fresh ingredients",
    "driving convertible car, sunglasses, coastal highway",
    "picnic in park, blanket, basket, sunny day",
    "dancing at rooftop party, cocktail dress, city lights",
    "morning routine, skincare, bathroom mirror, natural light",
    "evening walk in city, street lights, stylish coat",
]

MODELING_PROMPTS = [
    "fashion photoshoot, designer dress, studio lighting, pose",
    "swimsuit on beach, ocean waves, summer vibes",
    "lingerie modeling, boudoir style, soft lighting, elegant",
    "high fashion editorial, avant-garde outfit, dramatic makeup",
    "fitness model, gym workout, athletic body, motivational",
    "glamour portrait, jewelry, evening gown, red carpet",
    "street style fashion, urban background, trendy outfit",
    "bikini poolside, luxury resort, tropical paradise",
    "artistic nude, silhouette, dramatic shadows, tasteful",
    "lingerie set, bedroom setting, romantic atmosphere",
    "fashion week runway, spotlight, confident walk",
    "magazine cover shot, bold makeup, striking pose",
]

TECH_PROMPTS = [
    "holding smartphone, tech review setup, modern desk, gadgets",
    "VR headset experience, futuristic room, neon lights",
    "gaming setup, RGB lighting, gaming chair, focused expression",
    "AI conference presentation, stage, professional attire",
    "coding session, multiple monitors, dark mode, developer vibe",
    "unboxing latest iPhone, tech influencer style, clean background",
    "smart home control panel, futuristic interface, sleek design",
    "drone photography, holding controller, outdoor tech",
    "electric vehicle charging, modern car, sustainable tech",
    "robotics lab, interacting with robot arm, science background",
    "cryptocurrency trading, multiple screens, financial charts",
    "podcast recording, microphone, studio setup, tech discussion",
]

ROMANTIC_PROMPTS = [
    "candlelit dinner, wine glass, intimate atmosphere, elegant dress",
    "bedroom selfie, silk robe, morning light, seductive smile",
    "bubble bath, rose petals, candles, relaxing spa vibe",
    "lingerie on bed, suggestive pose, soft focus, romantic",
    "kissing mirror reflection, bathroom steam, intimate moment",
    "couple roleplay POV, reaching toward camera, inviting expression",
    "nightwear modeling, sheer fabric, bedroom lighting",
    "sensual massage oil, back view, spa treatment",
    "valentine's theme, red lingerie, roses, passionate",
    "anniversary celebration, champagne, elegant underwear",
    "private show concept, stage lighting, performance outfit",
    "fantasy fulfillment, costume play, themed setting",
]

PROFESSIONAL_PROMPTS = [
    "corporate headshot, blazer, neutral background, professional",
    "business meeting, conference room, presenting to team",
    "networking event, cocktail attire, confident smile",
    "office portrait, desk, laptop, successful entrepreneur",
    "speaking at conference, podium, audience blurred",
    "magazine interview, studio lighting, thoughtful expression",
    "award ceremony, holding trophy, formal gown",
    "press photo, media wall, brand logos, confident",
    "executive portrait, corner office, city skyline",
    "thought leadership, book signing, author photo",
    "panel discussion, moderator, professional event",
    "company founder, startup office, vision board",
]

LINKEDIN_PROMPTS = [
    "professional headshot, solid color background, business suit",
    "office environment, working at desk, corporate attire",
    "conference speaking, thought leader, industry event",
    "team collaboration, meeting room, leadership role",
    "award winner, certificate, achievement photo",
    "industry expert, bookshelf background, intellectual",
    "entrepreneur portrait, startup setting, innovative",
    "consultant headshot, clean background, trustworthy",
    "executive presence, boardroom, authority figure",
    "career milestone, promotion celebration, professional",
]

ALL_PROMPTS = {
    "lifestyle": LIFESTYLE_PROMPTS,
    "modeling": MODELING_PROMPTS,
    "tech": TECH_PROMPTS,
    "romantic": ROMANTIC_PROMPTS,
    "professional": PROFESSIONAL_PROMPTS,
    "linkedin": LINKEDIN_PROMPTS,
}

print(f"✅ Loaded prompts for {len(ALL_PROMPTS)} categories")
for cat, prompts in ALL_PROMPTS.items():
    print(f"   {cat}: {len(prompts)} prompts")

print("\n✅ CELL 4 COMPLETE")
print("=" * 70)

# CELL 5: GENERATE ALL CONTENT
# ============================================================================
print("\n" + "=" * 70)
print("🚀 STARTING MASS CONTENT GENERATION")
print("=" * 70)
print(f"\nCategories: {len(ALL_PROMPTS)}")
print(f"Total prompts: {sum(len(p) for p in ALL_PROMPTS.values())}")
print(f"Images per prompt: 3")
print(f"Estimated total: ~{sum(len(p) for p in ALL_PROMPTS.values()) * 3} images")
print(f"Estimated time: 60-90 minutes")
print(f"\n⏳ Starting now...\n")

total_generated = 0
stats = {}

for category, prompts in ALL_PROMPTS.items():
    output_dir = f"{BASE_DIR}/{category}"
    count = generate_batch(category, prompts, output_dir, per_prompt=3)
    stats[category] = count
    total_generated += count

print("\n" + "=" * 70)
print("🎉 GENERATION COMPLETE!")
print("=" * 70)
print(f"\n📊 SUMMARY:")
for cat, count in stats.items():
    print(f"   {cat:15} {count:3} images")
print(f"\n   TOTAL: {total_generated} images")
print(f"\n💾 Location: {BASE_DIR}/")
print("=" * 70)

# CELL 6: DOWNLOAD ALL - SINGLE MASTER ZIP
# ============================================================================
from google.colab import files
import zipfile
from datetime import datetime

print("\n📥 Creating master ZIP archive...")

# Create ONE master ZIP with all categories
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
master_zip = f"/content/luna_vega_complete_{timestamp}.zip"

with zipfile.ZipFile(master_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for category in CATEGORIES:
        category_dir = f"{BASE_DIR}/{category}"
        for filename in os.listdir(category_dir):
            if filename.endswith('.png'):
                full_path = os.path.join(category_dir, filename)
                arcname = f"{category}/{filename}"
                zipf.write(full_path, arcname)

zip_size = os.path.getsize(master_zip) / (1024*1024)
print(f"✅ Master ZIP created: {master_zip}")
print(f"📦 Size: {zip_size:.1f} MB")
print(f"📊 Contains: {total_generated} images in {len(CATEGORIES)} categories")

print(f"\n🚀 DOWNLOAD STARTING NOW...")
print("(Check your browser's Downloads folder)")

files.download(master_zip)

print(f"\n✅ Download complete!")
print(f"\n💾 Extract to: /home/medy/Documents/apos-agent/content/")
print(f"   Files will be organized in subfolders by category")
print(f"\n🎉 LUNA VEGA CONTENT LIBRARY READY!")
print(f"   Total images: {total_generated}")
print(f"   Ready to dominate all platforms!")
print("=" * 70)
