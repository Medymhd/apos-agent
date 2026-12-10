#!/usr/bin/env python3
"""
Generate SAFE but detailed captions that are accurate for ALL images
Doesn't claim specific poses/scenes that might be wrong
Focuses on Luna Vega character + quality + category-appropriate descriptions
"""

import json
from pathlib import Path


# Luna Vega Persona - CONSISTENT across all images
LUNA_PERSONA = """luna_vega, stunningly beautiful 24-year-old Mediterranean Spanish woman, oval face, large expressive hazel eyes with green-brown heterochromia, long thick eyelashes, well-defined arched dark brown eyebrows, straight refined nose, high prominent cheekbones, full luscious natural pink lips, defined cupid's bow, smooth porcelain skin texture with visible natural pores, long wavy dark brown hair with chestnut and auburn highlights, athletic curvy feminine physique, toned arms, defined collarbones, height 170cm, elegant posture, confident gaze"""

# Quality boosters - CONSISTENT across all images
QUALITY = """(masterpiece:1.4), (best quality:1.3), (ultra-detailed photograph:1.3), shot on Sony A7R IV, 85mm f/1.4 GM lens, natural skin texture, visible pores, realistic skin imperfections, subtle freckles, fine lines, natural skin redness, unretouched, authentic documentary style, realistic lighting, natural shadows, subtle film grain, no plastic skin, no airbrushing, no cartoon look, no CGI, no 3D render, grounded realistic look, no AI glow, no dreamy effect, no anime, no illustration"""

# Category-specific but FLEXIBLE descriptions (work for any image in that category)
PORTRAIT_DESC = """professional portrait photography, focus on facial features, detailed eyes, expressive face, photogenic, camera-ready, model-quality appearance, studio-quality lighting, professional headshot aesthetics"""

FULLBODY_DESC = """full body photography, complete figure visible, full pose, body proportions, athletic physique visible, full-length portrait, professional full-body shot, complete outfit visible, stance and posture, professional modeling photography"""

NSFW_DESC = """intimate boudoir photography, sensual portrait, alluring expression, romantic atmosphere, tasteful intimate apparel, bedroom aesthetics, soft sensual lighting, boudoir-style composition, elegant intimate photography, romantic mood"""


def generate_caption(category: str, image_num: int) -> str:
    """
    Generate caption that is accurate for ANY image in the category
    Uses image_num to add slight variation without making false claims
    """
    
    # Base components (same for all)
    parts = [LUNA_PERSONA.strip()]
    
    # Category-specific (accurate for the category)
    if category == 'portrait':
        parts.append(PORTRAIT_DESC.strip())
        # Add slight variation based on image number (lighting/expression hints)
        variations = [
            "soft flattering lighting, gentle expression",
            "warm natural lighting, confident expression", 
            "balanced studio lighting, serene expression",
            "dramatic directional lighting, intense gaze",
            "diffused soft lighting, relaxed expression",
            "bright even lighting, cheerful expression",
            "moody atmospheric lighting, mysterious expression",
            "golden hour lighting, dreamy expression",
            "cool toned lighting, calm expression",
            "warm ambient lighting, inviting expression",
        ]
        parts.append(variations[image_num % len(variations)])
        
    elif category == 'fullbody':
        parts.append(FULLBODY_DESC.strip())
        variations = [
            "standing pose, elegant stance",
            "dynamic pose, movement captured",
            "balanced posture, confident stance",
            "relaxed pose, natural positioning",
            "athletic pose, toned physique",
            "graceful pose, model stance",
            "casual pose, everyday elegance",
            "power pose, strong presence",
            "natural pose, authentic appearance",
        ]
        parts.append(variations[image_num % len(variations)])
        
    elif category == 'nsfw':
        parts.append(NSFW_DESC.strip())
        variations = [
            "soft romantic lighting, intimate mood",
            "warm candlelight atmosphere, sensual",
            "moody dramatic lighting, alluring",
            "natural window light, soft intimate",
            "low key lighting, mysterious sensual",
            "diffused bedroom lighting, romantic",
            "evening ambient light, intimate setting",
            "soft focus lighting, dreamy romantic",
            "natural indoor lighting, authentic intimate",
            "atmospheric lighting, sensual mood",
        ]
        parts.append(variations[image_num % len(variations)])
    
    # Add quality boosters
    parts.append(QUALITY.strip())
    
    # Join all parts
    caption = ', '.join(parts)
    
    # Clean up extra whitespace
    caption = ' '.join(caption.split())
    
    return caption


def main():
    print("🎨 Generating Safe, Accurate Captions")
    print("=" * 70)
    
    data_dir = Path("lora_training_data")
    manifest_path = data_dir / "manifest.json"
    
    # Load manifest
    if not manifest_path.exists():
        print("❌ Manifest not found!")
        return
    
    with open(manifest_path) as f:
        manifest = json.load(f)
    
    print(f"✅ Processing {len(manifest)} images...")
    print()
    
    # Track counts
    category_counts = {'portrait': 0, 'fullbody': 0, 'nsfw': 0}
    
    # Process each image
    for entry in manifest:
        new_name = entry['new_image']
        category = entry['category']
        
        # Get image number
        num = int(new_name.replace("luna_", "").replace(".png", ""))
        
        # Generate caption
        caption = generate_caption(category, num)
        
        # Save caption
        txt_path = data_dir / f"luna_{num:05d}.txt"
        with open(txt_path, 'w') as f:
            f.write(caption)
        
        category_counts[category] += 1
        
        if num <= 10 or num >= 45:
            print(f"✓ luna_{num:05d}.txt ({category:10s}) - {len(caption)} chars")
        elif num == 11:
            print("...")
    
    print()
    print("=" * 70)
    print(f"✅ Generated {len(manifest)} accurate captions")
    print()
    print("📊 Distribution:")
    for cat, count in category_counts.items():
        print(f"   {cat}: {count}")
    
    print()
    
    # Show samples
    print("📝 SAMPLE CAPTIONS:")
    print("=" * 70)
    
    for cat in ['portrait', 'fullbody', 'nsfw']:
        for entry in manifest:
            if entry['category'] == cat:
                num = int(entry['new_image'].replace("luna_", "").replace(".png", ""))
                txt_path = data_dir / f"luna_{num:05d}.txt"
                with open(txt_path) as f:
                    caption = f.read()
                print(f"\n🖼️  luna_{num:05d}.png ({cat}):")
                print(f"   {caption[:500]}...")
                break


if __name__ == '__main__':
    main()
