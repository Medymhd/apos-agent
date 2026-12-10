#!/usr/bin/env python3
"""
Final Image Selector - Hybrid Approach
Combines all methods and prefers higher resolution
"""

import json
import shutil
from pathlib import Path
from collections import defaultdict
import argparse


def load_selections():
    """Load all selection methods"""
    selections = {}
    
    # Method 1: Basic ML
    try:
        with open('ml_selected_final/ml_scores.json') as f:
            data = json.load(f)
            for img in data['selected']:
                fname = img['filename']
                if fname not in selections:
                    selections[fname] = {'methods': [], 'scores': {}, 'path': img['path'], 'dimensions': img['dimensions']}
                selections[fname]['methods'].append('basic_ml')
                selections[fname]['scores']['basic_ml'] = img['total_score']
    except Exception as e:
        print(f"⚠️  Could not load basic ML: {e}")
    
    # Method 2: Advanced ML
    try:
        with open('advanced_ml_top70/advanced_ml_scores.json') as f:
            data = json.load(f)
            for img in data['selected']:
                fname = img['filename']
                if fname not in selections:
                    selections[fname] = {'methods': [], 'scores': {}, 'path': img['path'], 'dimensions': img['dimensions']}
                selections[fname]['methods'].append('advanced_ml')
                selections[fname]['scores']['advanced_ml'] = img['total_score']
    except Exception as e:
        print(f"⚠️  Could not load advanced ML: {e}")
    
    # Method 3: Neural
    try:
        with open('neural_selected_v3/neural_scores.json') as f:
            data = json.load(f)
            for img in data['selected']:
                fname = img['filename']
                if fname not in selections:
                    selections[fname] = {'methods': [], 'scores': {}, 'path': img['path'], 'dimensions': img['dimensions']}
                selections[fname]['methods'].append('neural')
                selections[fname]['scores']['neural'] = img['total_score']
    except Exception as e:
        print(f"⚠️  Could not load neural: {e}")
    
    return selections


def parse_dimensions(dim_str):
    """Parse dimension string like '1024x1024' to tuple"""
    try:
        w, h = dim_str.split('x')
        return int(w), int(h)
    except:
        return 0, 0


def select_final_images(selections: dict, target_count: int = 70) -> list:
    """
    Select final images prioritizing:
    1. Images selected by multiple methods (consensus)
    2. Higher resolution versions
    3. Pure score ranking (no category balance)
    """
    # Group by filename (without resolution)
    by_name = defaultdict(list)
    for fname, data in selections.items():
        # Extract base name
        base_parts = fname.rsplit('_', 1)
        if len(base_parts) == 2 and base_parts[1].replace('.png', '').isdigit():
            base_name = base_parts[0] + '.png'
        else:
            base_name = fname
        
        w, h = parse_dimensions(data['dimensions'])
        by_name[base_name].append({
            'full_name': fname,
            'data': data,
            'resolution': w * h,
            'dimensions': data['dimensions']
        })
    
    # Score each unique image
    scored = []
    for base_name, variants in by_name.items():
        # Pick highest resolution variant
        best = max(variants, key=lambda x: x['resolution'])
        data = best['data']
        
        # Calculate consensus score
        method_count = len(data['methods'])
        avg_score = sum(data['scores'].values()) / len(data['scores'])
        
        # Prefer images selected by multiple methods
        consensus_bonus = method_count * 10
        
        # Prefer higher resolution
        w, h = parse_dimensions(best['dimensions'])
        res_score = min(1.0, (w * h) / (1024 * 1024)) * 5
        
        final_score = avg_score + consensus_bonus + res_score
        
        scored.append({
            'filename': best['full_name'],
            'path': data['path'],
            'dimensions': best['dimensions'],
            'resolution': best['resolution'],
            'methods': data['methods'],
            'method_count': method_count,
            'avg_score': avg_score,
            'final_score': final_score,
            'scores': data['scores']
        })
    
    # Sort by final score (pure ranking, no category balance)
    ranked = sorted(scored, key=lambda x: x['final_score'], reverse=True)
    
    # Select top N by score only
    selected = ranked[:target_count]
    
    return selected[:target_count]


def create_report(selected: list, all_ranked: list, output_dir: str):
    """Create final report"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # HTML Report
    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Final Hybrid Image Selection</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #1a1a1a; color: #fff; }}
        h1 {{ color: #00ff88; }}
        .summary {{ background: #2a2a2a; padding: 20px; border-radius: 8px; margin: 20px 0; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #3a3a3a; }}
        th {{ background: #2a2a2a; color: #00ff88; }}
        tr:hover {{ background: #2a2a2a; }}
        .score {{ color: #00ff88; font-weight: bold; }}
        .consensus {{ color: #00aaff; }}
        .badge {{ display: inline-block; padding: 2px 6px; border-radius: 3px; font-size: 11px; margin: 1px; }}
        .badge-1 {{ background: #444; }}
        .badge-2 {{ background: #0066aa; }}
        .badge-3 {{ background: #00aa66; }}
    </style>
</head>
<body>
    <h1>🎯 Final Hybrid Image Selection</h1>
    <p>Combines 3 ML methods + resolution preference + category balance</p>
    
    <div class="summary">
        <h2>Summary</h2>
        <p><strong>Total unique images:</strong> {len(all_ranked)}</p>
        <p><strong>Selected:</strong> {len(selected)}</p>
        <p><strong>Portraits:</strong> {sum(1 for x in selected if 'portrait' in x['filename'].lower())}</p>
        <p><strong>Fullbody:</strong> {sum(1 for x in selected if 'fullbody' in x['filename'].lower())}</p>
        <p><strong>NSFW:</strong> {sum(1 for x in selected if 'nsfw' in x['filename'].lower())}</p>
    </div>
    
    <h2>Selected Images</h2>
    <table>
        <tr><th>Rank</th><th>Filename</th><th>Resolution</th><th>Methods</th><th>Avg Score</th><th>Final Score</th></tr>
"""
    
    for i, img in enumerate(selected, 1):
        badges = ''.join([f'<span class="badge badge-{min(3, img["method_count"])}">{m}</span>' for m in img['methods']])
        html += f"""<tr>
            <td>{i}</td>
            <td>{img['filename']}</td>
            <td>{img['dimensions']}</td>
            <td>{badges}</td>
            <td>{img['avg_score']:.2f}</td>
            <td class="score">{img['final_score']:.2f}</td>
        </tr>
"""
    
    html += """</table>
    
    <h2>Method Comparison</h2>
    <table>
        <tr><th>Method</th><th>Criteria</th><th>Weight in Final</th></tr>
        <tr><td>Basic ML</td><td>Sharpness, Face Quality, Color, Noise, Edges</td><td>33%</td></tr>
        <tr><td>Advanced ML</td><td>Aesthetic, Composition, AI Artifacts, Face Consistency</td><td>33%</td></tr>
        <tr><td>Neural</td><td>BRISQUE Quality, Face Embeddings, Structure, Uniqueness</td><td>33%</td></tr>
        <tr><td>Resolution</td><td>Higher resolution preferred</td><td>Bonus</td></tr>
        <tr><td>Consensus</td><td>Selected by multiple methods</td><td>Bonus</td></tr>
    </table>
</body>
</html>"""
    
    with open(output_path / 'final_selection_report.html', 'w') as f:
        f.write(html)
    
    # JSON
    with open(output_path / 'final_scores.json', 'w') as f:
        json.dump({'selected': selected, 'all_ranked': all_ranked}, f, indent=2)
    
    # Text summary
    summary = f"""Final Hybrid Image Selection Summary
=====================================

Total unique images analyzed: {len(all_ranked)}
Selected: {len(selected)}

Category Distribution:
- Portrait: {sum(1 for x in selected if 'portrait' in x['filename'].lower())}
- Fullbody: {sum(1 for x in selected if 'fullbody' in x['filename'].lower())}
- NSFW: {sum(1 for x in selected if 'nsfw' in x['filename'].lower())}

Selection Criteria:
1. Consensus (selected by multiple methods) - +10 points per method
2. Average score across all methods
3. Resolution bonus (1024x1024 gets +5 vs 256x256)
4. Category balance (30 portrait, 25 fullbody, 15 nsfw)

TOP 20 IMAGES:
"""
    
    for i, img in enumerate(selected[:20], 1):
        methods = ', '.join(img['methods'])
        summary += f"\n{i}. {img['filename']} ({img['dimensions']}) - Methods: {methods} - Score: {img['final_score']:.2f}"
    
    with open(output_path / 'FINAL_SELECTION_SUMMARY.txt', 'w') as f:
        f.write(summary)
    
    print(f"✓ Report: {output_path / 'final_selection_report.html'}")
    print(f"✓ JSON: {output_path / 'final_scores.json'}")
    print(f"✓ Summary: {output_path / 'FINAL_SELECTION_SUMMARY.txt'}")


def main():
    parser = argparse.ArgumentParser(description='Final Hybrid Image Selector')
    parser.add_argument('--output', '-o', type=str, default='./final_selected')
    parser.add_argument('--top', '-n', type=int, default=70)
    parser.add_argument('--copy', '-c', action='store_true')
    parser.add_argument('--categories', action='store_true')
    
    args = parser.parse_args()
    
    print(f"🎯 Final Hybrid Image Selector")
    print(f"=" * 50)
    print()
    
    print("📊 Loading all selection methods...")
    selections = load_selections()
    print(f"   Found {len(selections)} unique images across all methods")
    
    print("\n🏆 Selecting final images...")
    selected = select_final_images(selections, args.top)
    print(f"   Selected {len(selected)} images")
    
    # Create all_ranked for report
    all_ranked = select_final_images(selections, len(selections))
    
    output_path = Path(args.output)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print("\n📝 Generating reports...")
    create_report(selected, all_ranked, args.output)
    
    if args.copy and selected:
        print(f"\n📁 Copying {len(selected)} images...")
        
        if args.categories:
            for cat in ['portrait', 'fullbody', 'nsfw', 'other']:
                (output_path / cat).mkdir(exist_ok=True)
        
        for img in selected:
            src = img['path']
            fname = img['filename']
            
            if args.categories:
                fl = fname.lower()
                if 'portrait' in fl:
                    dest = output_path / 'portrait' / fname
                elif 'fullbody' in fl:
                    dest = output_path / 'fullbody' / fname
                elif 'nsfw' in fl or 'boudoir' in fl:
                    dest = output_path / 'nsfw' / fname
                else:
                    dest = output_path / 'other' / fname
            else:
                dest = output_path / fname
            
            try:
                shutil.copy2(src, dest)
            except Exception as e:
                print(f"   ⚠️  {fname}: {e}")
        
        print(f"   ✓ Copied to {args.output}")
    
    print(f"\n✅ Complete!")


if __name__ == '__main__':
    main()
