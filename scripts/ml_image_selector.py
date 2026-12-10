#!/usr/bin/env python3
"""
ML-Based Image Selection Script
Uses multiple computer vision metrics to score and rank images

Criteria:
1. Sharpness (Laplacian variance)
2. Face detection quality
3. Color harmony & saturation
4. Brightness/contrast balance
5. Noise level
6. Edge density (detail)
7. Resolution score

Output: Ranked list with scores and selected best images
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

import cv2
import numpy as np
from PIL import Image
from skimage import metrics, filters, feature


class ImageScorer:
    """Score images using multiple ML/CV criteria"""
    
    def __init__(self, min_resolution=(512, 512)):
        self.min_resolution = min_resolution
        self.weights = {
            'sharpness': 0.25,
            'face_quality': 0.20,
            'color_harmony': 0.15,
            'brightness': 0.15,
            'noise_level': 0.10,
            'edge_density': 0.10,
            'resolution': 0.05,
        }
        
        # Load face cascade
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
    
    def calculate_sharpness(self, image: np.ndarray) -> float:
        """Calculate Laplacian variance for sharpness detection"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        variance = laplacian.var()
        # Normalize to 0-1 range (typical variance: 0-500 for blurry, 500-2000+ for sharp)
        score = min(variance / 2000, 1.0)
        return score
    
    def detect_faces(self, image: np.ndarray) -> dict:
        """Detect faces and return quality metrics"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50)
        )
        
        if len(faces) == 0:
            return {'count': 0, 'quality': 0.5, 'size_score': 0.3}
        
        # Calculate face quality based on size relative to image
        h, w = image.shape[:2]
        face_scores = []
        for (x, y, fw, fh) in faces:
            face_area = fw * fh
            image_area = h * w
            size_ratio = face_area / image_area
            # Ideal face size: 5-20% of image
            if 0.05 <= size_ratio <= 0.3:
                size_score = 1.0
            elif size_ratio < 0.05:
                size_score = size_ratio / 0.05
            else:
                size_score = max(0, 1.0 - (size_ratio - 0.3) / 0.5)
            face_scores.append(size_score)
        
        avg_size_score = np.mean(face_scores)
        # Penalize multiple faces slightly for portrait use
        count_penalty = 0.9 ** (len(faces) - 1) if len(faces) > 1 else 1.0
        
        return {
            'count': len(faces),
            'quality': avg_size_score * count_penalty,
            'size_score': avg_size_score
        }
    
    def calculate_color_harmony(self, image: np.ndarray) -> float:
        """Analyze color distribution and saturation"""
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        
        # Saturation score (moderate saturation is usually best)
        sat_mean = np.mean(s) / 255.0
        sat_std = np.std(s) / 255.0
        # Prefer moderate-high saturation with some variation
        sat_score = min(1.0, sat_mean * 1.2) * (0.5 + sat_std)
        
        # Hue distribution (diversity of colors)
        hue_hist = cv2.calcHist([h], [0], None, [180], [0, 180])
        hue_entropy = -np.sum((hue_hist / hue_hist.sum()) * np.log(hue_hist / hue_hist.sum() + 1e-10))
        hue_score = min(1.0, hue_entropy / 5.0)  # Normalize entropy
        
        color_score = (sat_score * 0.6) + (hue_score * 0.4)
        return color_score
    
    def calculate_brightness(self, image: np.ndarray) -> float:
        """Evaluate brightness and contrast balance"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray) / 255.0
        contrast = np.std(gray) / 255.0
        
        # Ideal brightness: 0.4-0.7
        if 0.4 <= brightness <= 0.7:
            brightness_score = 1.0
        elif brightness < 0.4:
            brightness_score = brightness / 0.4
        else:
            brightness_score = max(0, 1.0 - (brightness - 0.7) / 0.3)
        
        # Good contrast: 0.1-0.4
        if 0.1 <= contrast <= 0.4:
            contrast_score = 1.0
        elif contrast < 0.1:
            contrast_score = contrast / 0.1
        else:
            contrast_score = max(0, 1.0 - (contrast - 0.4) / 0.3)
        
        return (brightness_score * 0.6) + (contrast_score * 0.4)
    
    def calculate_noise(self, image: np.ndarray) -> float:
        """Estimate noise level (lower is better)"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32)
        
        # Use Gaussian blur to estimate noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        noise = gray - blurred
        noise_std = np.std(noise)
        
        # Lower noise = higher score
        # Typical noise std: 5-15 for clean, 15-30+ for noisy
        noise_score = max(0, 1.0 - (noise_std - 5) / 25)
        return noise_score
    
    def calculate_edge_density(self, image: np.ndarray) -> float:
        """Measure detail through edge detection"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = feature.canny(gray / 255.0)
        edge_density = np.sum(edges) / edges.size
        
        # Ideal edge density: 0.05-0.2
        if 0.05 <= edge_density <= 0.2:
            return 1.0
        elif edge_density < 0.05:
            return edge_density / 0.05
        else:
            return max(0, 1.0 - (edge_density - 0.2) / 0.3)
    
    def calculate_resolution_score(self, image: np.ndarray) -> float:
        """Score based on resolution"""
        h, w = image.shape[:2]
        min_w, min_h = self.min_resolution
        
        if w < min_w or h < min_h:
            return 0.0
        
        # Score based on how much above minimum
        area = w * h
        min_area = min_w * min_h
        ratio = area / min_area
        
        # Diminishing returns after 2x minimum
        score = min(1.0, np.log2(ratio + 1) / 2)
        return score
    
    def score_image(self, image_path: str) -> dict:
        """Calculate comprehensive score for an image"""
        try:
            # Load image
            image = cv2.imread(str(image_path))
            if image is None:
                return {'error': 'Failed to load image'}
            
            # Calculate all metrics
            sharpness = self.calculate_sharpness(image)
            face_data = self.detect_faces(image)
            color_harmony = self.calculate_color_harmony(image)
            brightness = self.calculate_brightness(image)
            noise = self.calculate_noise(image)
            edge_density = self.calculate_edge_density(image)
            resolution = self.calculate_resolution_score(image)
            
            # Calculate weighted total
            total_score = (
                sharpness * self.weights['sharpness'] +
                face_data['quality'] * self.weights['face_quality'] +
                color_harmony * self.weights['color_harmony'] +
                brightness * self.weights['brightness'] +
                noise * self.weights['noise_level'] +
                edge_density * self.weights['edge_density'] +
                resolution * self.weights['resolution']
            )
            
            h, w = image.shape[:2]
            
            return {
                'path': str(image_path),
                'filename': os.path.basename(image_path),
                'dimensions': f"{w}x{h}",
                'total_score': round(total_score * 100, 2),
                'metrics': {
                    'sharpness': round(sharpness * 100, 2),
                    'face_quality': round(face_data['quality'] * 100, 2),
                    'face_count': face_data['count'],
                    'color_harmony': round(color_harmony * 100, 2),
                    'brightness': round(brightness * 100, 2),
                    'noise_level': round(noise * 100, 2),
                    'edge_density': round(edge_density * 100, 2),
                    'resolution': round(resolution * 100, 2),
                }
            }
            
        except Exception as e:
            return {'error': str(e), 'path': str(image_path)}


def find_images(source_dir: str, extensions=None) -> list:
    """Find all images in directory"""
    if extensions is None:
        extensions = ['.png', '.jpg', '.jpeg', '.webp', '.bmp']
    
    images = []
    source_path = Path(source_dir)
    
    for ext in extensions:
        images.extend(source_path.rglob(f'*{ext}'))
        images.extend(source_path.rglob(f'*{ext.upper()}'))
    
    return sorted(set(images))


def select_best_images(scores: list, top_n: int = 50, min_score: float = 60.0) -> list:
    """Select best images based on scores"""
    # Filter out errors
    valid = [s for s in scores if 'error' not in s]
    
    # Filter by minimum score
    qualified = [s for s in valid if s['total_score'] >= min_score]
    
    # Sort by total score
    ranked = sorted(qualified, key=lambda x: x['total_score'], reverse=True)
    
    return ranked[:top_n]


def convert_to_native(obj):
    """Convert numpy types to native Python types for JSON serialization"""
    if isinstance(obj, dict):
        return {k: convert_to_native(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_to_native(i) for i in obj]
    elif isinstance(obj, (np.integer, np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32)):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    return obj


def create_selection_report(results: dict, output_dir: str):
    """Create HTML report and summary files"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Convert numpy types to native Python for JSON
    results = convert_to_native(results)
    
    # Create HTML report
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>ML Image Selection Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #1a1a1a; color: #fff; }}
        h1 {{ color: #00ff88; }}
        .summary {{ background: #2a2a2a; padding: 20px; border-radius: 8px; margin: 20px 0; }}
        .image-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 15px; }}
        .image-card {{ background: #2a2a2a; border-radius: 8px; overflow: hidden; }}
        .image-card img {{ width: 100%; height: 200px; object-fit: cover; }}
        .image-info {{ padding: 10px; font-size: 12px; }}
        .score {{ color: #00ff88; font-weight: bold; }}
        .metrics {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5px; margin-top: 5px; }}
        .metric {{ background: #3a3a3a; padding: 3px 5px; border-radius: 3px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #3a3a3a; }}
        th {{ background: #2a2a2a; color: #00ff88; }}
        tr:hover {{ background: #2a2a2a; }}
    </style>
</head>
<body>
    <h1>🧬 ML-Based Image Selection Report</h1>
    <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    
    <div class="summary">
        <h2>Summary</h2>
        <p><strong>Total images analyzed:</strong> {results['total_analyzed']}</p>
        <p><strong>Images above threshold:</strong> {results['above_threshold']}</p>
        <p><strong>Selected:</strong> {len(results['selected'])}</p>
        <p><strong>Minimum score threshold:</strong> {results['min_score']}</p>
        <p><strong>Average score:</strong> {results['avg_score']:.2f}</p>
    </div>
    
    <h2>Selected Images (Top {len(results['selected'])})</h2>
    <table>
        <tr>
            <th>Rank</th>
            <th>Filename</th>
            <th>Score</th>
            <th>Dimensions</th>
            <th>Sharpness</th>
            <th>Face Quality</th>
            <th>Color</th>
        </tr>
"""
    
    for i, img in enumerate(results['selected'], 1):
        m = img['metrics']
        html_content += f"""
        <tr>
            <td>{i}</td>
            <td>{img['filename']}</td>
            <td class="score">{img['total_score']}</td>
            <td>{img['dimensions']}</td>
            <td>{m['sharpness']}</td>
            <td>{m['face_quality']} ({m['face_count']} faces)</td>
            <td>{m['color_harmony']}</td>
        </tr>
"""
    
    html_content += """
    </table>
    
    <h2>All Scores (Ranked)</h2>
    <table>
        <tr>
            <th>Rank</th>
            <th>Filename</th>
            <th>Total Score</th>
            <th>Sharpness</th>
            <th>Face</th>
            <th>Color</th>
            <th>Brightness</th>
            <th>Noise</th>
            <th>Edges</th>
            <th>Resolution</th>
        </tr>
"""
    
    for i, img in enumerate(results['all_ranked'], 1):
        m = img['metrics']
        html_content += f"""
        <tr>
            <td>{i}</td>
            <td>{img['filename']}</td>
            <td class="score">{img['total_score']}</td>
            <td>{m['sharpness']}</td>
            <td>{m['face_quality']}</td>
            <td>{m['color_harmony']}</td>
            <td>{m['brightness']}</td>
            <td>{m['noise_level']}</td>
            <td>{m['edge_density']}</td>
            <td>{m['resolution']}</td>
        </tr>
"""
    
    html_content += """
    </table>
</body>
</html>
"""
    
    with open(output_path / 'ml_selection_report.html', 'w') as f:
        f.write(html_content)
    
    # Create JSON data
    with open(output_path / 'ml_scores.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    # Create summary text
    summary = f"""ML-Based Image Selection Summary
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
================================

Total images analyzed: {results['total_analyzed']}
Images above threshold ({results['min_score']}): {results['above_threshold']}
Final selection: {len(results['selected'])}

Scoring Criteria Weights:
- Sharpness (Laplacian): 25%
- Face Quality: 20%
- Color Harmony: 15%
- Brightness/Contrast: 15%
- Noise Level: 10%
- Edge Density: 10%
- Resolution: 5%

TOP 10 IMAGES:
"""
    
    for i, img in enumerate(results['selected'][:10], 1):
        summary += f"\n{i}. {img['filename']} (Score: {img['total_score']}, {img['dimensions']})"
    
    summary += f"\n\nAverage score of selected: {results['avg_score']:.2f}\n"
    summary += f"Score range: {results['selected'][-1]['total_score'] if results['selected'] else 'N/A'} - {results['selected'][0]['total_score'] if results['selected'] else 'N/A'}\n"
    
    with open(output_path / 'ML_SELECTION_SUMMARY.txt', 'w') as f:
        f.write(summary)
    
    print(f"✓ Report saved to: {output_path / 'ml_selection_report.html'}")
    print(f"✓ JSON data saved to: {output_path / 'ml_scores.json'}")
    print(f"✓ Summary saved to: {output_path / 'ML_SELECTION_SUMMARY.txt'}")


def main():
    parser = argparse.ArgumentParser(description='ML-Based Image Selection')
    parser.add_argument('--source', '-s', type=str, required=True,
                       help='Source directory containing images')
    parser.add_argument('--output', '-o', type=str, default='./ml_selected',
                       help='Output directory for selected images and reports')
    parser.add_argument('--top', '-n', type=int, default=50,
                       help='Number of top images to select')
    parser.add_argument('--min-score', type=float, default=60.0,
                       help='Minimum score threshold (0-100)')
    parser.add_argument('--copy', '-c', action='store_true',
                       help='Copy selected images to output directory')
    parser.add_argument('--categories', type=str, nargs='+',
                       default=['portrait', 'fullbody', 'nsfw'],
                       help='Category folders to create')
    
    args = parser.parse_args()
    
    print(f"🔍 ML Image Selector")
    print(f"=" * 50)
    print(f"Source: {args.source}")
    print(f"Output: {args.output}")
    print(f"Selecting top {args.top} images with min score {args.min_score}")
    print()
    
    # Find all images
    print("📂 Finding images...")
    images = find_images(args.source)
    print(f"   Found {len(images)} images")
    
    if not images:
        print("❌ No images found!")
        sys.exit(1)
    
    # Score all images
    print("\n📊 Scoring images with ML criteria...")
    scorer = ImageScorer()
    scores = []
    
    for i, img_path in enumerate(images, 1):
        if i % 10 == 0:
            print(f"   Processing {i}/{len(images)}...")
        result = scorer.score_image(img_path)
        scores.append(result)
    
    print(f"   ✓ Scored {len(scores)} images")
    
    # Select best images
    print("\n🏆 Selecting best images...")
    selected = select_best_images(scores, args.top, args.min_score)
    print(f"   Selected {len(selected)} images")
    
    # Calculate statistics
    valid_scores = [s for s in scores if 'error' not in s]
    above_threshold = len([s for s in valid_scores if s['total_score'] >= args.min_score])
    avg_score = np.mean([s['total_score'] for s in selected]) if selected else 0
    
    # Prepare results
    all_ranked = sorted([s for s in scores if 'error' not in s], 
                       key=lambda x: x['total_score'], reverse=True)
    
    results = {
        'total_analyzed': len(images),
        'above_threshold': above_threshold,
        'selected': selected,
        'all_ranked': all_ranked,
        'min_score': args.min_score,
        'avg_score': avg_score,
        'timestamp': datetime.now().isoformat(),
    }
    
    # Create output directory and reports
    output_path = Path(args.output)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print("\n📝 Generating reports...")
    create_selection_report(results, args.output)
    
    # Copy selected images if requested
    if args.copy and selected:
        print(f"\n📁 Copying {len(selected)} selected images...")
        
        # Create category subdirectories
        for cat in args.categories:
            (output_path / cat).mkdir(exist_ok=True)
        
        # Distribute images by category based on filename
        for img in selected:
            fname = img['filename'].lower()
            src = img['path']
            
            if 'portrait' in fname:
                dest = output_path / 'portrait' / img['filename']
            elif 'fullbody' in fname or 'full_body' in fname:
                dest = output_path / 'fullbody' / img['filename']
            elif 'nsfw' in fname or 'boudoir' in fname:
                dest = output_path / 'nsfw' / img['filename']
            else:
                dest = output_path / img['filename']
            
            try:
                import shutil
                shutil.copy2(src, dest)
            except Exception as e:
                print(f"   ⚠️  Failed to copy {img['filename']}: {e}")
        
        print(f"   ✓ Images copied to {args.output}")
    
    print("\n✅ Selection complete!")
    print(f"\n📊 Quick Stats:")
    print(f"   Best score: {selected[0]['total_score'] if selected else 'N/A'}")
    print(f"   Lowest selected: {selected[-1]['total_score'] if selected else 'N/A'}")
    print(f"   Average: {avg_score:.2f}")
    
    return results


if __name__ == '__main__':
    main()
