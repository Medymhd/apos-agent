#!/usr/bin/env python3
"""
Rename and copy selected images with ranking and score in filename
Format: 1.luna_portrait_043_s84.99.48.png
        [rank].[original_name].[score].png
"""

import json
import shutil
from pathlib import Path
import argparse


def main():
    parser = argparse.ArgumentParser(description='Rename images with ranking and score')
    parser.add_argument('--source', '-s', type=str, default='final_hybrid_selected')
    parser.add_argument('--output', '-o', type=str, default='final_ranked_images')
    parser.add_argument('--scores', type=str, default='final_hybrid_selected/final_scores.json')
    
    args = parser.parse_args()
    
    print(f"📋 Renaming images with ranking and score")
    print(f"=" * 50)
    print(f"Source: {args.source}")
    print(f"Output: {args.output}")
    print(f"Scores: {args.scores}")
    print()
    
    # Load scores
    with open(args.scores) as f:
        data = json.load(f)
    
    selected = data['selected']
    
    # Create output directory
    output_path = Path(args.output)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"📁 Copying and renaming {len(selected)} images...")
    print()
    
    # Copy and rename
    renamed = []
    for i, img in enumerate(selected, 1):
        src = img['path']
        original_name = img['filename']
        score = img['final_score']
        rank = i
        
        # Parse original name
        name_parts = original_name.rsplit('.', 1)
        base_name = name_parts[0]
        ext = name_parts[1] if len(name_parts) > 1 else 'png'
        
        # Create new filename: rank.original_name.score.ext (score rounded to 2 decimals)
        score_rounded = round(score, 2)
        new_name = f"{rank}.{base_name}.{score_rounded}.{ext}"
        dest = output_path / new_name
        
        try:
            shutil.copy2(src, dest)
            renamed.append({
                'rank': rank,
                'original': original_name,
                'new': new_name,
                'score': score,
                'dimensions': img['dimensions']
            })
            print(f"  {rank:3}. {original_name} → {new_name}")
        except Exception as e:
            print(f"  ⚠️  Failed to copy {original_name}: {e}")
    
    print()
    print(f"✅ Copied {len(renamed)} images to {args.output}")
    
    # Create manifest
    manifest = f"""Ranked Image Manifest
Generated: {Path.cwd() / args.output}
================================

Total images: {len(renamed)}

Format: [rank].[original_name].[score].png

"""
    
    for img in renamed:
        manifest += f"{img['rank']:3}. {img['new']} (Score: {img['score']}, {img['dimensions']})\n"
    
    with open(output_path / 'MANIFEST.txt', 'w') as f:
        f.write(manifest)
    
    # Create JSON manifest
    with open(output_path / 'ranking_data.json', 'w') as f:
        json.dump(renamed, f, indent=2)
    
    print(f"📄 Manifest: {output_path / 'MANIFEST.txt'}")
    print(f"📄 JSON: {output_path / 'ranking_data.json'}")


if __name__ == '__main__':
    main()
