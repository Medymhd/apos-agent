#!/usr/bin/env python3
"""
Regenerate detailed captions for LoRA training images
Uses Luna Vega persona from generation script for consistency
"""

import os
from pathlib import Path
import json


# Luna Vega Persona (from LV Z IMAGE TURBO FB+PORTRAIT+NSFWA FINAL.py)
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

# Detailed caption templates by category
PORTRAIT_CAPTIONS = [
    f"""{LUNA_BASE}, professional headshot portrait, studio softbox lighting, neutral gray background, direct eye contact, subtle closed-mouth smile, confident expression, sharp focus on eyes, bokeh background, commercial photography, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, close-up portrait, golden hour sunlight, warm glow, outdoor natural setting, soft breeze blowing hair, dreamy expression, rim lighting, lens flare, romantic atmosphere, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, dramatic portrait, Rembrandt lighting, chiaroscuro effect, dark moody background, intense gaze, mysterious atmosphere, film noir aesthetic, high contrast, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, natural makeup look, fresh faced, morning light through window, bedroom setting, casual intimate vibe, soft smile, lifestyle photography, authentic moment, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, glamorous portrait, red lipstick, smoky eye makeup, evening gown, elegant updo hairstyle, sophisticated luxury, fashion editorial style, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, athletic portrait, sportswear outfit, gym setting, determined expression, sweat on skin, post-workout glow, fitness photography, motivational, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, artistic portrait, silhouette against sunset, profile view, wind-swept hair, dramatic sky, fine art photography, golden hour, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, corporate business portrait, professional blazer, office environment, confident power pose, executive presence, headshot for LinkedIn, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, casual selfie portrait, phone camera angle, natural lighting, bedroom background, relaxed genuine smile, everyday authentic, social media style, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, vintage film portrait, Kodak Portra aesthetic, warm tones, slight film grain, nostalgic mood, timeless classic, analog photography, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, editorial fashion portrait, vogue magazine style, dramatic lighting, bold makeup, avant-garde styling, high-end fashion, runway ready, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, environmental portrait, urban street background, city life context, confident stride, metropolitan aesthetic, street style photography, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, black and white portrait, monochrome photography, dramatic contrast, timeless elegance, classic Hollywood glamour, Ansel Adams style, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, bokeh portrait, shallow depth of field, creamy background blur, sharp focus on eyes, professional portrait, f/1.4 aperture, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, natural light portrait, window light, soft diffused illumination, gentle shadows, serene peaceful expression, meditation pose, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, high-key portrait, bright lighting, minimal shadows, clean fresh look, commercial beauty photography, skincare advertisement, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, low-key portrait, dramatic shadows, moody atmosphere, mysterious vibe, artistic chiaroscuro, film noir lighting, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, beach portrait, ocean waves background, salt-kissed hair, natural sun-kissed glow, carefree summer vibes, coastal lifestyle, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, rooftop portrait, city skyline at dusk, urban sophistication, confident gaze, modern metropolitan, night lights bokeh, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, garden portrait, blooming flowers background, spring freshness, soft romantic lighting, feminine grace, cottage core aesthetic, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, coffee shop portrait, cozy cafe ambiance, warm ambient lighting, casual chic outfit, relaxed weekend, latte art, lifestyle blogger, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, library portrait, bookshelf background, intellectual atmosphere, thoughtful expression, academic aesthetic, reading glasses, scholarly, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, concert venue portrait, stage lighting, dynamic colorful illumination, energetic vibe, music festival, live performance, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, minimalist portrait, solid color background, clean simple composition, focus on facial features, modern minimalist, studio backdrop, {REALISM_BOOSTERS}""",
]

FULLBODY_CAPTIONS = [
    f"""{LUNA_BASE}, full body shot, standing pose, professional studio lighting, seamless white background, fashion catalog style, elegant stance, hands on hips, confident posture, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, full body portrait, walking pose, urban street setting, candid movement, flowing hair, dynamic composition, street fashion photography, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, full body shot, sitting pose on stool, studio lighting, legs crossed, elegant posture, high heels, fashion editorial, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, full body portrait, athletic stance, sportswear outfit, gym environment, toned physique visible, fitness model, motivational pose, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, full body shot, beach setting, bikini outfit, ocean waves, sunset lighting, vacation vibes, travel photography, carefree expression, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, full body portrait, evening gown, red carpet event, glamorous pose, paparazzi style, flash photography, celebrity look, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, full body shot, casual outfit, jeans and t-shirt, urban background, relaxed pose, hands in pockets, everyday style, street photography, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, full body portrait, yoga pose, athletic wear, studio setting, flexible stance, wellness lifestyle, zen expression, natural lighting, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, full body shot, business attire, professional suit, office environment, power stance, executive presence, corporate headshot, {REALISM_BOOSTERS}""",
]

NSFW_CAPTIONS = [
    f"""{LUNA_BASE}, intimate portrait, lace lingerie, bedroom setting, soft romantic lighting, sensual expression, boudoir photography, elegant and tasteful, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, artistic nude, silhouette against window, natural light, shadow play, fine art photography, tasteful composition, gallery worthy, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, intimate boudoir, silk robe partially open, luxurious bedroom, candlelight atmosphere, sensual mood, romantic setting, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, glamour shot, designer lingerie, studio lighting, confident seductive expression, fashion editorial style, high-end boudoir, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, intimate portrait, sheer clothing, moody lighting, mysterious atmosphere, artistic composition, fine art nude, tasteful and elegant, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, boudoir session, lace bodysuit, hotel room setting, afternoon light through curtains, relaxed sensual pose, luxury lifestyle, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, artistic portrait, implied nude, creative shadows, dramatic lighting, fine art photography, gallery exhibition style, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, intimate setting, satin lingerie, bedroom environment, soft focus, dreamy atmosphere, romantic boudoir, professional photography, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, glamour photography, elegant lingerie set, studio backdrop, confident pose, sensual expression, high fashion boudoir, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, intimate portrait, lace bralette, natural lighting, window seat, contemplative mood, artistic composition, tasteful nude art, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, boudoir photography, silk kimono, luxurious interior, candlelight ambiance, romantic atmosphere, sensual elegance, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, artistic nude study, classical pose, dramatic shadows, renaissance painting style, fine art photography, museum quality, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, intimate lingerie shot, designer pieces, bedroom setting, soft diffused light, sensual but tasteful, professional boudoir, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, glamour portrait, corset and stockings, vintage aesthetic, film noir lighting, seductive expression, classic pinup style, {REALISM_BOOSTERS}""",
    
    f"""{LUNA_BASE}, intimate boudoir, lace teddy, hotel suite, city lights through window, evening atmosphere, sophisticated sensuality, {REALISM_BOOSTERS}""",
]


def get_caption_for_image(filename: str, category: str, index: int) -> str:
    """Get appropriate caption based on category and index"""
    
    if category == 'portrait':
        captions = PORTRAIT_CAPTIONS
        # Cycle through captions if more images than templates
        caption = captions[index % len(captions)].strip()
        # Remove extra whitespace
        caption = ' '.join(caption.split())
        return caption
    
    elif category == 'fullbody':
        captions = FULLBODY_CAPTIONS
        caption = captions[index % len(captions)].strip()
        caption = ' '.join(caption.split())
        return caption
    
    elif category == 'nsfw':
        captions = NSFW_CAPTIONS
        caption = captions[index % len(captions)].strip()
        caption = ' '.join(caption.split())
        return caption
    
    else:
        # Default detailed caption
        caption = f"""{LUNA_BASE}, professional photography, high quality, detailed, {REALISM_BOOSTERS}"""
        return ' '.join(caption.split())


def main():
    print("📝 Regenerating Detailed Captions")
    print("=" * 60)
    
    # Load manifest to get categories
    manifest_path = Path("lora_training_data/manifest.json")
    if manifest_path.exists():
        with open(manifest_path) as f:
            manifest = json.load(f)
        print(f"✅ Loaded manifest with {len(manifest)} images")
    else:
        print("⚠️  Manifest not found, will auto-detect categories")
        manifest = None
    
    # Process images
    data_dir = Path("lora_training_data")
    updated = 0
    
    for txt_file in sorted(data_dir.glob("luna_*.txt")):
        # Get image number
        num = txt_file.stem.replace("luna_", "")
        
        # Determine category
        if manifest:
            # Find matching entry in manifest
            entry = None
            for m in manifest:
                if m['new_image'] == f"luna_{num}.png":
                    entry = m
                    break
            
            if entry:
                category = entry['category']
                # Use index from manifest position
                index = manifest.index(entry)
            else:
                category = 'portrait'  # default
                index = int(num) - 1
        else:
            # Auto-detect from original filename if available
            category = 'portrait'
            index = int(num) - 1
        
        # Generate new caption
        new_caption = get_caption_for_image(txt_file.name, category, index)
        
        # Write updated caption
        with open(txt_file, 'w') as f:
            f.write(new_caption)
        
        updated += 1
        print(f"  ✓ luna_{num}.txt - {category}")
    
    print(f"\n✅ Updated {updated} caption files")
    print(f"\n📊 Category Distribution:")
    
    # Count categories
    categories = {'portrait': 0, 'fullbody': 0, 'nsfw': 0, 'other': 0}
    if manifest:
        for m in manifest:
            cat = m['category']
            categories[cat] = categories.get(cat, 0) + 1
    
    for cat, count in categories.items():
        if count > 0:
            print(f"   {cat}: {count}")
    
    print(f"\n💡 Caption length: ~{len(LUNA_BASE) + len(REALISM_BOOSTERS)} characters")
    print(f"   (Much more detailed than previous ~75 characters)")


if __name__ == '__main__':
    main()
