#!/usr/bin/env python3
"""
Prepare images for LoRA training:
1. Copy to clean folder
2. Rename sequentially (luna_00001.png, luna_00002.png, etc.)
3. Generate caption files (.txt for each image)
4. Create training config
"""

import shutil
import json
from pathlib import Path
import argparse


def main():
    parser = argparse.ArgumentParser(description='Prepare LoRA Training Data')
    parser.add_argument('--source', '-s', type=str, default='final_ranked_images')
    parser.add_argument('--output', '-o', type=str, default='lora_training_data')
    parser.add_argument('--trigger', '-t', type=str, default='luna vega',
                       help='Trigger word for training')
    parser.add_argument('--class-word', '-c', type=str, default='woman',
                       help='Class word for regularization')
    
    args = parser.parse_args()
    
    print(f"🎨 Preparing LoRA Training Data")
    print(f"=" * 50)
    print(f"Source: {args.source}")
    print(f"Output: {args.output}")
    print(f"Trigger: '{args.trigger}'")
    print(f"Class: '{args.class_word}'")
    print()
    
    # Create output directory
    output_path = Path(args.output)
    if output_path.exists():
        print(f"⚠️  {output_path} exists, cleaning...")
        shutil.rmtree(output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Find all PNG files
    source_path = Path(args.source)
    images = sorted(source_path.glob('*.png'), key=lambda x: int(x.name.split('.')[0]))
    
    print(f"📁 Found {len(images)} images")
    print()
    
    # Default captions by category
    default_captions = {
        'portrait': f"{args.trigger} portrait photo of a {args.class_word}, professional photography, high quality, detailed face",
        'fullbody': f"{args.trigger} full body photo of a {args.class_word}, professional photography, high quality, full pose",
        'nsfw': f"{args.trigger} photo of a {args.class_word}, professional photography, high quality, intimate",
    }
    
    # Copy and rename
    manifest = []
    for i, img_path in enumerate(images, 1):
        # New sequential name
        new_name = f"luna_{i:05d}.png"
        txt_name = f"luna_{i:05d}.txt"
        
        dest_img = output_path / new_name
        dest_txt = output_path / txt_name
        
        # Copy image
        shutil.copy2(img_path, dest_img)
        
        # Determine category and create caption
        fname = img_path.name.lower()
        if 'portrait' in fname:
            caption = default_captions['portrait']
            category = 'portrait'
        elif 'fullbody' in fname:
            caption = default_captions['fullbody']
            category = 'fullbody'
        elif 'nsfw' in fname:
            caption = default_captions['nsfw']
            category = 'nsfw'
        else:
            caption = f"{args.trigger} photo of a {args.class_word}, professional photography, high quality"
            category = 'other'
        
        # Write caption file
        with open(dest_txt, 'w') as f:
            f.write(caption)
        
        # Extract score from filename
        parts = img_path.name.split('.')
        score = parts[-2] if len(parts) > 2 else 'N/A'
        
        manifest.append({
            'rank': i,
            'original': img_path.name,
            'new_image': new_name,
            'new_caption': txt_name,
            'category': category,
            'score': score
        })
        
        print(f"  {i:3}. {new_name} ← {img_path.name} ({category})")
    
    print()
    print(f"✅ Prepared {len(manifest)} images")
    
    # Create manifest
    with open(output_path / 'manifest.json', 'w') as f:
        json.dump(manifest, f, indent=2)
    
    # Create summary
    categories = {}
    for m in manifest:
        cat = m['category']
        categories[cat] = categories.get(cat, 0) + 1
    
    summary = f"""LoRA Training Data Summary
==========================

Total images: {len(manifest)}
Trigger word: {args.trigger}
Class word: {args.class_word}

Category Distribution:
"""
    for cat, count in sorted(categories.items()):
        summary += f"- {cat}: {count} images\n"
    
    summary += f"""
Files Created:
- {len(manifest)} PNG images (luna_00001.png - luna_{len(manifest):05d}.png)
- {len(manifest)} TXT captions (luna_00001.txt - luna_{len(manifest):05d}.txt)
- manifest.json (full mapping)

Training Tips:
- Use 1000-2000 training steps for 50 images
- Learning rate: 1e-5 to 4e-5
- Batch size: 1-2 (depending on VRAM)
- Use --network_dim 16 or 32
- Regularization images: 100-200 of same class
"""
    
    with open(output_path / 'TRAINING_SUMMARY.txt', 'w') as f:
        f.write(summary)
    
    # Create Kohya config template
    config = {
        "general": {
            "workspace_dir": str(output_path.absolute()),
            "output_dir": str(output_path.absolute() / "output"),
            "logging_dir": str(output_path.absolute() / "logs"),
        },
        "training": {
            "pretrained_model_name_or_path": "stablediffusionapi/sdxl-unstable",
            "train_data_dir": str(output_path.absolute()),
            "output_name": "luna_vega_lora",
            "max_train_steps": str(len(manifest) * 40),  # ~40 steps per image
            "learning_rate": "2e-5",
            "train_batch_size": "1",
            "gradient_accumulation_steps": "1",
            "network_dim": "32",
            "network_alpha": "16",
            "mixed_precision": "fp16",
        },
        "caption": {
            "caption_extension": ".txt",
            "batch_size": "1",
        }
    }
    
    with open(output_path / 'kohya_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"\n📄 Manifest: {output_path / 'manifest.json'}")
    print(f"📄 Summary: {output_path / 'TRAINING_SUMMARY.txt'}")
    print(f"📄 Config: {output_path / 'kohya_config.json'}")
    
    print(f"\n✅ Ready for LoRA training!")
    print(f"\n📊 Distribution:")
    for cat, count in sorted(categories.items()):
        print(f"   {cat}: {count}")


if __name__ == '__main__':
    main()
