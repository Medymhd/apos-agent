#!/usr/bin/env python3
"""
Analyze images and generate accurate captions based on actual content
Uses computer vision to detect: pose, setting, lighting, etc.
"""

import os
import cv2
import numpy as np
from pathlib import Path
from PIL import Image


# Luna Vega Persona (consistent base)
LUNA_BASE = """luna_vega, stunningly beautiful 24-year-old woman, Mediterranean Spanish heritage, oval face shape, large expressive hazel eyes (green-brown heterochromia), long thick eyelashes, well-defined arched eyebrows (dark brown), straight refined nose, high prominent cheekbones, full luscious lips (natural pink), defined cupid's bow, strong jawline, smooth porcelain skin texture with natural pores, long wavy dark brown hair (chestnut with auburn highlights), athletic curvy feminine physique, toned arms, defined collarbones, height 5'7" (170cm), elegant posture, confident gaze"""

REALISM_BOOSTERS = """(masterpiece, best quality, ultra-detailed photograph:1.3), shot on Sony A7R IV, 85mm f/1.4 GM lens, natural skin texture, visible pores, subtle imperfections, freckles, fine lines, natural redness, unretouched, authentic documentary style, realistic lighting, natural shadows, film grain, no plastic skin, no airbrushing, no cartoon look, grounded realistic look, no AI glow, no dreamy effect"""


def analyze_image(image_path: str) -> dict:
    """Analyze image to determine content"""
    img = cv2.imread(str(image_path))
    if img is None:
        return {'error': 'Could not load image'}
    
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Load cascades
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    body_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_fullbody.xml')
    
    # Detect faces
    faces = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(50, 50))
    
    # Detect body
    bodies = body_cascade.detectMultiScale(gray, 1.1, 5, minSize=(100, 200))
    
    # Calculate face/body ratios
    face_area = sum([fw*fh for (x,y,fw,fh) in faces])
    body_area = sum([bw*bh for (x,y,bw,bh) in bodies])
    image_area = h * w
    
    face_ratio = face_area / image_area
    body_ratio = body_area / image_area
    
    # Determine shot type
    if face_ratio > 0.15:
        shot_type = 'close-up portrait'
    elif face_ratio > 0.05:
        shot_type = 'portrait headshot'
    elif body_ratio > 0.3:
        shot_type = 'full body shot'
    else:
        shot_type = 'three-quarter shot'
    
    # Analyze brightness
    brightness = np.mean(gray)
    if brightness > 180:
        lighting = 'bright high-key lighting'
    elif brightness > 120:
        lighting = 'balanced natural lighting'
    elif brightness > 80:
        lighting = 'moody low-key lighting'
    else:
        lighting = 'dramatic dark lighting'
    
    # Analyze contrast
    contrast = np.std(gray)
    if contrast > 80:
        contrast_desc = 'high contrast'
    elif contrast > 40:
        contrast_desc = 'moderate contrast'
    else:
        contrast_desc = 'soft low contrast'
    
    # Analyze color saturation
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    saturation = np.mean(hsv[:,:,1])
    if saturation > 150:
        color_desc = 'vibrant saturated colors'
    elif saturation > 80:
        color_desc = 'natural colors'
    else:
        color_desc = 'muted desaturated tones'
    
    # Detect if indoor/outdoor (simplified - based on color distribution)
    # Sky typically has blue tones
    lower_blue = np.array([100, 50, 50])
    upper_blue = np.array([130, 255, 255])
    mask = cv2.inRange(hsv, lower_blue, upper_blue)
    sky_ratio = np.sum(mask > 0) / mask.size
    
    if sky_ratio > 0.1:
        setting = 'outdoor setting'
    else:
        setting = 'indoor studio setting'
    
    # Detect pose (simplified - based on body aspect ratio)
    if len(bodies) > 0:
        x, y, bw, bh = bodies[0]
        aspect_ratio = bh / bw
        if aspect_ratio > 2.5:
            pose = 'standing pose'
        elif aspect_ratio > 1.5:
            pose = 'sitting pose'
        else:
            pose = 'reclining pose'
    else:
        pose = 'head and shoulders'
    
    # Detect background complexity
    edges = cv2.Canny(gray, 50, 150)
    edge_density = np.sum(edges > 0) / edges.size
    if edge_density > 0.1:
        background = 'detailed background'
    else:
        background = 'clean simple background'
    
    return {
        'shot_type': shot_type,
        'lighting': lighting,
        'contrast': contrast_desc,
        'colors': color_desc,
        'setting': setting,
        'pose': pose,
        'background': background,
        'face_count': len(faces),
        'dimensions': f'{w}x{h}',
        'brightness': brightness,
        'face_ratio': face_ratio,
        'body_ratio': body_ratio,
    }


def generate_caption(analysis: dict, category: str) -> str:
    """Generate caption based on analysis"""
    
    # Base Luna description
    caption_parts = [LUNA_BASE]
    
    # Shot type and pose
    if category == 'portrait':
        if analysis['face_ratio'] > 0.15:
            caption_parts.append('extreme close-up portrait')
        elif analysis['face_ratio'] > 0.08:
            caption_parts.append('close-up face portrait')
        else:
            caption_parts.append('professional headshot portrait')
        
        # Expression (inferred from brightness)
        if analysis['brightness'] > 150:
            caption_parts.append('bright cheerful expression')
        elif analysis['brightness'] > 100:
            caption_parts.append('neutral confident expression')
        else:
            caption_parts.append('serious intense expression')
    
    elif category == 'fullbody':
        caption_parts.append(f'full body shot, {analysis["pose"]}')
        
        if analysis['pose'] == 'standing pose':
            caption_parts.append('elegant stance, weight on one leg')
        elif analysis['pose'] == 'sitting pose':
            caption_parts.append('seated on stool or chair, legs crossed')
        else:
            caption_parts.append('dynamic pose')
    
    elif category == 'nsfw':
        caption_parts.append('intimate boudoir photography')
        
        if analysis['brightness'] > 150:
            caption_parts.append('soft romantic lighting')
        elif analysis['brightness'] > 100:
            caption_parts.append('sensual moody atmosphere')
        else:
            caption_parts.append('dramatic shadow play')
    
    # Lighting
    caption_parts.append(analysis['lighting'])
    
    # Setting
    caption_parts.append(analysis['setting'])
    
    # Background
    if analysis['background'] == 'clean simple background':
        caption_parts.append('minimalist backdrop, focus on subject')
    else:
        caption_parts.append('environmental context visible')
    
    # Colors and contrast
    caption_parts.append(analysis['colors'])
    caption_parts.append(analysis['contrast'])
    
    # Quality boosters
    caption_parts.append(REALISM_BOOSTERS)
    
    # Join all parts
    caption = ', '.join(caption_parts)
    
    # Clean up extra spaces
    caption = ' '.join(caption.split())
    
    return caption


def main():
    print("🔍 Analyzing Images and Generating Accurate Captions")
    print("=" * 70)
    
    data_dir = Path("lora_training_data")
    
    # Load manifest for categories
    manifest_path = data_dir / "manifest.json"
    if manifest_path.exists():
        import json
        with open(manifest_path) as f:
            manifest = json.load(f)
        print(f"✅ Loaded manifest with {len(manifest)} images")
    else:
        print("⚠️  Manifest not found")
        manifest = []
    
    # Analyze each image
    results = []
    
    for img_file in sorted(data_dir.glob("luna_*.png")):
        num = img_file.stem.replace("luna_", "")
        
        # Get category from manifest
        category = 'portrait'  # default
        for m in manifest:
            if m['new_image'] == img_file.name:
                category = m['category']
                break
        
        print(f"\n📸 Analyzing luna_{num}.png ({category})...")
        
        # Analyze image
        analysis = analyze_image(str(img_file))
        
        if 'error' in analysis:
            print(f"   ⚠️  {analysis['error']}")
            continue
        
        # Generate caption
        caption = generate_caption(analysis, category)
        
        # Save caption
        txt_file = data_dir / f"luna_{num}.txt"
        with open(txt_file, 'w') as f:
            f.write(caption)
        
        # Store result
        results.append({
            'number': num,
            'category': category,
            'analysis': analysis,
            'caption_preview': caption[:100] + '...'
        })
        
        print(f"   ✓ Shot: {analysis['shot_type']}")
        print(f"   ✓ Pose: {analysis['pose']}")
        print(f"   ✓ Lighting: {analysis['lighting']}")
        print(f"   ✓ Setting: {analysis['setting']}")
    
    print(f"\n{'='*70}")
    print(f"✅ Analyzed and captioned {len(results)} images")
    
    # Show sample
    print(f"\n📝 SAMPLE CAPTIONS:")
    print(f"{'='*70}")
    
    for r in results[:3]:
        txt_file = data_dir / f"luna_{r['number']}.txt"
        with open(txt_file) as f:
            full_caption = f.read()
        print(f"\n🖼️  luna_{r['number']}.png ({r['category']}):")
        print(f"   {full_caption[:300]}...")


if __name__ == '__main__':
    main()
