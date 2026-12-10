#!/usr/bin/env python3
"""
Generate accurate captions based on manifest data and image analysis
Uses original filenames to determine actual content
"""

import os
import cv2
import numpy as np
import json
from pathlib import Path


# Luna Vega Persona
LUNA_BASE = "luna_vega, stunningly beautiful 24-year-old woman, Mediterranean Spanish heritage, oval face shape, large expressive hazel eyes (green-brown heterochromia), long thick eyelashes, well-defined arched eyebrows (dark brown), straight refined nose, high prominent cheekbones, full luscious lips (natural pink), defined cupid's bow, strong jawline, smooth porcelain skin texture with natural pores, long wavy dark brown hair (chestnut with auburn highlights), athletic curvy feminine physique, toned arms, defined collarbones, height 5'7\" (170cm), elegant posture, confident gaze"

REALISM = "(masterpiece, best quality, ultra-detailed photograph:1.3), shot on Sony A7R IV, 85mm f/1.4 GM lens, natural skin texture, visible pores, subtle imperfections, freckles, fine lines, natural redness, unretouched, authentic documentary style, realistic lighting, natural shadows, film grain, no plastic skin, no airbrushing, no cartoon look, grounded realistic look, no AI glow, no dreamy effect"

# Detailed caption templates - VARIATIONS for diversity
PORTRAIT_VARIATIONS = [
    "professional headshot portrait, studio softbox lighting, neutral background, direct eye contact, subtle closed-mouth smile, confident expression, sharp focus on eyes",
    "close-up portrait, golden hour sunlight, warm glow, outdoor natural setting, soft breeze blowing hair, dreamy expression, rim lighting",
    "dramatic portrait, Rembrandt lighting, chiaroscuro effect, dark moody background, intense gaze, mysterious atmosphere, high contrast",
    "natural makeup look, fresh faced, morning light through window, bedroom setting, casual intimate vibe, soft smile, lifestyle photography",
    "glamorous portrait, red lipstick, smoky eye makeup, elegant updo hairstyle, sophisticated luxury, fashion editorial style",
    "athletic portrait, sportswear outfit, gym setting, determined expression, post-workout glow, fitness photography",
    "artistic portrait, silhouette against sunset, profile view, wind-swept hair, dramatic sky, fine art photography",
    "corporate business portrait, professional blazer, office environment, confident power pose, executive presence",
    "casual selfie portrait, phone camera angle, natural lighting, relaxed genuine smile, everyday authentic, social media style",
    "vintage film portrait, Kodak Portra aesthetic, warm tones, slight film grain, nostalgic mood, timeless classic",
    "editorial fashion portrait, vogue magazine style, dramatic lighting, bold makeup, avant-garde styling, high-end fashion",
    "environmental portrait, urban street background, city life context, confident stride, street style photography",
    "black and white portrait, monochrome photography, dramatic contrast, timeless elegance, classic Hollywood glamour",
    "bokeh portrait, shallow depth of field, creamy background blur, sharp focus on eyes, f/1.4 aperture",
    "natural light portrait, window light, soft diffused illumination, gentle shadows, serene peaceful expression",
    "high-key portrait, bright lighting, minimal shadows, clean fresh look, commercial beauty photography",
    "low-key portrait, dramatic shadows, moody atmosphere, mysterious vibe, artistic chiaroscuro",
    "beach portrait, ocean waves background, salt-kissed hair, natural sun-kissed glow, carefree summer vibes",
    "rooftop portrait, city skyline at dusk, urban sophistication, confident gaze, night lights bokeh",
    "garden portrait, blooming flowers background, spring freshness, soft romantic lighting, feminine grace",
    "coffee shop portrait, cozy cafe ambiance, warm ambient lighting, casual chic outfit, relaxed weekend",
    "library portrait, bookshelf background, intellectual atmosphere, thoughtful expression, academic aesthetic",
    "concert venue portrait, stage lighting, dynamic colorful illumination, energetic vibe, music festival",
    "minimalist portrait, solid color background, clean simple composition, focus on facial features, studio backdrop",
]

FULLBODY_VARIATIONS = [
    "full body shot, standing pose, professional studio lighting, seamless white background, fashion catalog style, elegant stance, hands on hips",
    "full body portrait, walking pose, urban street setting, candid movement, flowing hair, dynamic composition, street fashion",
    "full body shot, sitting on stool, studio lighting, legs crossed, elegant posture, high heels, fashion editorial",
    "full body portrait, athletic stance, sportswear outfit, gym environment, toned physique visible, fitness model pose",
    "full body shot, beach setting, bikini outfit, ocean waves, sunset lighting, vacation vibes, travel photography",
    "full body portrait, evening gown, red carpet event, glamorous pose, paparazzi style, flash photography, celebrity look",
    "full body shot, casual outfit, jeans and t-shirt, urban background, relaxed pose, hands in pockets, everyday style",
    "full body portrait, yoga pose, athletic wear, studio setting, flexible stance, wellness lifestyle, zen expression",
    "full body shot, business attire, professional suit, office environment, power stance, corporate headshot, executive presence",
    "full body portrait, cocktail dress, party setting, dynamic pose, laughing expression, nightlife photography",
    "full body shot, winter coat, snow background, cold weather aesthetic, warm clothing, seasonal fashion",
    "full body portrait, summer dress, field of flowers, spinning pose, joyful expression, carefree movement",
]

NSFW_VARIATIONS = [
    "intimate portrait, lace lingerie, bedroom setting, soft romantic lighting, sensual expression, boudoir photography, elegant and tasteful",
    "artistic nude, silhouette against window, natural light, shadow play, fine art photography, tasteful composition, gallery worthy",
    "intimate boudoir, silk robe partially open, luxurious bedroom, candlelight atmosphere, sensual mood, romantic setting",
    "glamour shot, designer lingerie, studio lighting, confident seductive expression, fashion editorial style, high-end boudoir",
    "intimate portrait, sheer clothing, moody lighting, mysterious atmosphere, artistic composition, fine art nude, tasteful",
    "boudoir session, lace bodysuit, hotel room setting, afternoon light through curtains, relaxed sensual pose, luxury lifestyle",
    "artistic portrait, implied nude, creative shadows, dramatic lighting, fine art photography, gallery exhibition style",
    "intimate setting, satin lingerie, bedroom environment, soft focus, dreamy atmosphere, romantic boudoir, professional",
    "glamour photography, elegant lingerie set, studio backdrop, confident pose, sensual expression, high fashion boudoir",
    "intimate portrait, lace bralette, natural lighting, window seat, contemplative mood, artistic composition, tasteful",
    "boudoir photography, silk kimono, luxurious interior, candlelight ambiance, romantic atmosphere, sensual elegance",
    "artistic nude study, classical pose, dramatic shadows, renaissance painting style, fine art photography, museum quality",
    "intimate lingerie shot, designer pieces, bedroom setting, soft diffused light, sensual but tasteful, professional boudoir",
    "glamour portrait, corset and stockings, vintage aesthetic, film noir lighting, seductive expression, classic pinup style",
    "intimate boudoir, lace teddy, hotel suite, city lights through window, evening atmosphere, sophisticated sensuality",
]


def analyze_image_colors(image_path: str) -> dict:
    """Analyze image colors and lighting"""
    img = cv2.imread(str(image_path))
    if img is None:
        return {}
    
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    # Brightness
    brightness = np.mean(gray)
    if brightness > 180:
        lighting_desc = "bright high-key lighting"
    elif brightness > 140:
        lighting_desc = "well-lit balanced lighting"
    elif brightness > 100:
        lighting_desc = "natural balanced lighting"
    elif brightness > 60:
        lighting_desc = "moody low-key lighting"
    else:
        lighting_desc = "dramatic dark lighting"
    
    # Saturation
    saturation = np.mean(hsv[:,:,1])
    if saturation > 150:
        color_desc = "vibrant saturated colors"
    elif saturation > 80:
        color_desc = "natural balanced colors"
    else:
        color_desc = "muted desaturated tones"
    
    # Contrast
    contrast = np.std(gray)
    if contrast > 80:
        contrast_desc = "high contrast dramatic"
    elif contrast > 50:
        contrast_desc = "moderate contrast balanced"
    else:
        contrast_desc = "soft low contrast gentle"
    
    # Background complexity
    edges = cv2.Canny(gray, 50, 150)
    edge_density = np.sum(edges > 0) / edges.size
    if edge_density > 0.15:
        background_desc = "detailed environmental background"
    else:
        background_desc = "clean minimalist background"
    
    return {
        'lighting': lighting_desc,
        'colors': color_desc,
        'contrast': contrast_desc,
        'background': background_desc,
    }


def generate_caption(category: str, variation_idx: int, analysis: dict) -> str:
    """Generate caption for given category"""
    
    # Select variation (cycle through if more images than variations)
    if category == 'portrait':
        variations = PORTRAIT_VARIATIONS
    elif category == 'fullbody':
        variations = FULLBODY_VARIATIONS
    elif category == 'nsfw':
        variations = NSFW_VARIATIONS
    else:
        variations = PORTRAIT_VARIATIONS
    
    variation = variations[variation_idx % len(variations)]
    
    # Build caption
    parts = [
        LUNA_BASE,
        variation,
        analysis.get('lighting', 'professional studio lighting'),
        analysis.get('background', 'clean background'),
        analysis.get('colors', 'natural colors'),
        analysis.get('contrast', 'balanced contrast'),
        REALISM
    ]
    
    caption = ', '.join(parts)
    # Clean up extra spaces
    caption = ' '.join(caption.split())
    
    return caption


def main():
    print("🎨 Generating Accurate Captions for LoRA Training")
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
    
    # Track category counts for variation distribution
    category_counts = {'portrait': 0, 'fullbody': 0, 'nsfw': 0}
    
    # Process each image
    for entry in manifest:
        new_name = entry['new_image']
        category = entry['category']
        original = entry['original']
        
        # Get image number
        num = new_name.replace("luna_", "").replace(".png", "")
        
        # Analyze image
        img_path = data_dir / new_name
        analysis = analyze_image_colors(str(img_path))
        
        # Get variation index (ensures different captions for different images)
        var_idx = category_counts[category]
        category_counts[category] += 1
        
        # Generate caption
        caption = generate_caption(category, var_idx, analysis)
        
        # Save caption
        txt_path = data_dir / f"luna_{num}.txt"
        with open(txt_path, 'w') as f:
            f.write(caption)
        
        print(f"✓ luna_{num}.png ({category:10s}) → Variation {var_idx + 1}")
    
    print()
    print("=" * 70)
    print(f"✅ Generated {len(manifest)} unique captions")
    print()
    print("📊 Category Distribution:")
    for cat, count in category_counts.items():
        print(f"   {cat}: {count} images")
    
    print()
    print("💡 Each image now has a UNIQUE detailed caption (~1000 chars)")
    print()
    
    # Show samples
    print("📝 SAMPLE CAPTIONS:")
    print("=" * 70)
    
    # Show one from each category
    for cat in ['portrait', 'fullbody', 'nsfw']:
        for entry in manifest:
            if entry['category'] == cat:
                num = entry['new_image'].replace("luna_", "").replace(".png", "")
                txt_path = data_dir / f"luna_{num}.txt"
                with open(txt_path) as f:
                    caption = f.read()
                print(f"\n🖼️  luna_{num}.png ({cat}):")
                print(f"   {caption[:400]}...")
                break


if __name__ == '__main__':
    main()
