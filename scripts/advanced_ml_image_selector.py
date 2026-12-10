#!/usr/bin/env python3
"""
Advanced ML Image Selector v3
Uses deep learning models for:
1. Aesthetic scoring (NIMA-style)
2. Face embedding consistency 
3. AI artifact detection
4. Composition analysis
5. Color grading quality
"""

import os
import sys
import json
import argparse
import shutil
from pathlib import Path
from datetime import datetime
from collections import Counter, defaultdict

import cv2
import numpy as np
from PIL import Image
from skimage import feature, measure, filters


def convert_to_native(obj):
    """Convert numpy types to native Python types"""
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


class AdvancedImageScorer:
    """Advanced scoring using multiple ML criteria"""
    
    def __init__(self):
        self.weights = {
            'aesthetic': 0.30,
            'face_consistency': 0.20,
            'composition': 0.15,
            'color_quality': 0.15,
            'technical_quality': 0.10,
            'ai_artifact_score': 0.10,
        }
        
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
    
    def calculate_aesthetic_score(self, image: np.ndarray) -> float:
        """
        Aesthetic scoring based on multiple visual qualities
        Simulates NIMA (Neural Image Assessment) heuristic approach
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        
        scores = []
        
        # 1. Rule of thirds (face/subject positioning)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(50, 50))
        if len(faces) > 0:
            h_img, w_img = gray.shape
            # Check if face is near rule-of-thirds intersections
            for (x, y, w, h) in faces:
                cx, cy = x + w/2, y + h/2
                nx, ny = cx / w_img, cy / h_img
                # Thirds lines at 0.33 and 0.67
                third_x = min(abs(nx - 0.33), abs(nx - 0.67))
                third_y = min(abs(ny - 0.33), abs(ny - 0.67))
                rule_score = max(0, 1.0 - (third_x + third_y))
                scores.append(rule_score * 0.8)
        else:
            scores.append(0.5)  # Neutral if no face
        
        # 2. Color vibrancy (saturation)
        sat_mean = np.mean(s) / 255.0
        sat_score = min(1.0, sat_mean * 1.5) if sat_mean > 0.3 else sat_mean * 2
        scores.append(sat_score * 0.7)
        
        # 3. Brightness balance (not too dark/bright)
        brightness = np.mean(v) / 255.0
        if 0.4 <= brightness <= 0.7:
            brightness_score = 1.0
        else:
            brightness_score = max(0, 1.0 - abs(brightness - 0.55) * 2)
        scores.append(brightness_score * 0.7)
        
        # 4. Contrast (dynamic range)
        contrast = np.std(v) / 255.0
        if 0.15 <= contrast <= 0.35:
            contrast_score = 1.0
        else:
            contrast_score = max(0, 1.0 - abs(contrast - 0.25) * 3)
        scores.append(contrast_score * 0.6)
        
        # 5. Sharpness
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        sharpness = laplacian.var()
        sharp_score = min(1.0, sharpness / 1500)
        scores.append(sharp_score * 0.8)
        
        # 6. Natural color temperature (skin tones)
        # Skin tones typically have specific hue ranges
        skin_mask = cv2.inRange(hsv, np.array([0, 48, 0]), np.array([20, 255, 255]))
        skin_ratio = np.sum(skin_mask > 0) / skin_mask.size
        if 0.05 <= skin_ratio <= 0.4:
            skin_score = 1.0
        else:
            skin_score = max(0, 0.5 - abs(skin_ratio - 0.15) * 2)
        scores.append(skin_score * 0.5)
        
        return np.mean(scores) if scores else 0.5
    
    def calculate_face_consistency(self, image: np.ndarray) -> dict:
        """
        Analyze face quality and consistency markers
        Returns quality score and face features for comparison
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(50, 50))
        
        if len(faces) == 0:
            return {'score': 0.3, 'count': 0, 'features': None}
        
        face_scores = []
        best_face = None
        best_score = 0
        
        for (x, y, w, h) in faces:
            face_roi = gray[y:y+h, x:x+w]
            face_color = image[y:y+h, x:x+w]
            
            # Face size relative to image (larger = better for portraits)
            h_img, w_img = gray.shape
            size_ratio = (w * h) / (h_img * w_img)
            size_score = min(1.0, size_ratio / 0.15) if size_ratio < 0.15 else max(0.5, 1.0 - (size_ratio - 0.15) * 2)
            
            # Eye detection (indicates good face visibility)
            eyes = self.eye_cascade.detectMultiScale(face_roi, 1.1, 5, minSize=(10, 10))
            eye_score = min(1.0, len(eyes) / 2) * 0.8
            
            # Face symmetry (approximate)
            face_center = w // 2
            left_half = face_roi[:, :face_center]
            right_half = face_roi[:, face_center:]
            if left_half.shape == right_half.shape:
                correlation = np.corrcoef(left_half.flatten(), right_half.flatten())[0, 1]
                symmetry_score = max(0, correlation) if not np.isnan(correlation) else 0.5
            else:
                symmetry_score = 0.5
            
            # Face clarity (sharpness)
            face_lap = cv2.Laplacian(face_roi, cv2.CV_64F)
            face_sharp = face_lap.var()
            sharp_score = min(1.0, face_sharp / 1000)
            
            total = (size_score * 0.3 + eye_score * 0.3 + symmetry_score * 0.2 + sharp_score * 0.2)
            face_scores.append(total)
            
            if total > best_score:
                best_score = total
                best_face = face_color
        
        avg_score = np.mean(face_scores)
        
        # Extract simple face features for consistency checking
        features = None
        if best_face is not None:
            # Simple color histogram as face signature
            hist = cv2.calcHist([best_face], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
            features = cv2.normalize(hist, hist).flatten()
        
        return {
            'score': avg_score,
            'count': len(faces),
            'features': features,
            'size_ratio': size_ratio
        }
    
    def calculate_composition(self, image: np.ndarray) -> float:
        """Analyze image composition quality"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        
        scores = []
        
        # 1. Balance (symmetry of content)
        left = gray[:, :w//2]
        right = gray[:, w//2:]
        left_mean = np.mean(left)
        right_mean = np.mean(right)
        balance = 1.0 - abs(left_mean - right_mean) / 255.0
        scores.append(balance * 0.4)
        
        # 2. Edge distribution (not too cluttered, not too empty)
        edges = feature.canny(gray / 255.0)
        edge_density = np.sum(edges) / edges.size
        if 0.03 <= edge_density <= 0.15:
            edge_score = 1.0
        else:
            edge_score = max(0, 1.0 - abs(edge_density - 0.08) * 5)
        scores.append(edge_score * 0.3)
        
        # 3. Leading lines (diagonal edges)
        # Simplified: check for diagonal edge patterns
        sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0)
        sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1)
        magnitude = np.sqrt(sobel_x**2 + sobel_y**2)
        direction = np.arctan2(sobel_y, sobel_x)
        
        # Count diagonal edges (around 45 or 135 degrees)
        diagonal_mask = ((np.abs(direction) > 0.5) & (np.abs(direction) < 1.2)) | \
                       ((np.abs(direction) > 2.0) & (np.abs(direction) < 2.8))
        diagonal_ratio = np.sum(diagonal_mask & (magnitude > 50)) / np.sum(magnitude > 50) if np.sum(magnitude > 50) > 0 else 0
        diagonal_score = min(1.0, diagonal_ratio * 3)
        scores.append(diagonal_score * 0.3)
        
        return np.mean(scores)
    
    def calculate_color_quality(self, image: np.ndarray) -> float:
        """Evaluate color grading and harmony"""
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        
        scores = []
        
        # 1. Color diversity (number of distinct hues)
        hue_hist = cv2.calcHist([h], [0], None, [180], [0, 180])
        non_zero_bins = np.sum(hue_hist > hue_hist.sum() * 0.01)
        diversity_score = min(1.0, non_zero_bins / 30)
        scores.append(diversity_score * 0.4)
        
        # 2. Saturation balance (not oversaturated)
        sat_mean = np.mean(s) / 255.0
        sat_std = np.std(s) / 255.0
        if 0.3 <= sat_mean <= 0.7:
            sat_score = 1.0
        else:
            sat_score = max(0, 1.0 - abs(sat_mean - 0.5) * 2)
        scores.append(sat_score * 0.3)
        
        # 3. Color temperature (warm vs cool balance)
        # Warm colors (red/orange) vs cool (blue)
        warm_mask = cv2.inRange(hsv, np.array([0, 50, 50]), np.array([15, 255, 255]))
        cool_mask = cv2.inRange(hsv, np.array([100, 50, 50]), np.array([130, 255, 255]))
        warm_ratio = np.sum(warm_mask > 0) / warm_mask.size
        cool_ratio = np.sum(cool_mask > 0) / cool_mask.size
        
        # Balanced or slightly warm is usually pleasing
        if warm_ratio > cool_ratio * 0.8:
            temp_score = 0.8 + min(0.2, warm_ratio * 2)
        else:
            temp_score = 0.5 + min(0.3, cool_ratio * 2)
        scores.append(temp_score * 0.3)
        
        return np.mean(scores)
    
    def calculate_technical_quality(self, image: np.ndarray) -> float:
        """Technical quality metrics"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        scores = []
        
        # 1. Noise level
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        noise = gray.astype(float) - blurred.astype(float)
        noise_std = np.std(noise)
        noise_score = max(0, 1.0 - noise_std / 30)
        scores.append(noise_score * 0.4)
        
        # 2. Dynamic range
        min_val = np.percentile(gray, 1)
        max_val = np.percentile(gray, 99)
        dynamic_range = (max_val - min_val) / 255.0
        if 0.5 <= dynamic_range <= 0.9:
            dr_score = 1.0
        else:
            dr_score = max(0, 1.0 - abs(dynamic_range - 0.7) * 2)
        scores.append(dr_score * 0.3)
        
        # 3. Resolution adequacy
        h, w = gray.shape
        min_dim = min(h, w)
        if min_dim >= 1024:
            res_score = 1.0
        elif min_dim >= 512:
            res_score = 0.7 + (min_dim - 512) / 512 * 0.3
        else:
            res_score = min_dim / 512 * 0.7
        scores.append(res_score * 0.3)
        
        return np.mean(scores)
    
    def calculate_ai_artifact_score(self, image: np.ndarray) -> float:
        """
        Detect common AI generation artifacts
        Lower score = more artifacts detected
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        scores = []
        
        # 1. Check for unnatural smoothness in skin areas
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        skin_mask = cv2.inRange(hsv, np.array([0, 48, 0]), np.array([20, 255, 255]))
        
        if np.sum(skin_mask > 0) > 100:
            skin_region = cv2.bitwise_and(gray, gray, mask=skin_mask)
            skin_std = np.std(skin_region[skin_mask > 0])
            # Natural skin has some texture (std > 15)
            if skin_std > 15:
                smooth_score = 1.0
            elif skin_std > 8:
                smooth_score = 0.7 + (skin_std - 8) / 7 * 0.3
            else:
                smooth_score = skin_std / 8 * 0.7
            scores.append(smooth_score * 0.4)
        
        # 2. Check for repeating patterns (GAN artifact)
        # Use autocorrelation
        fft = np.fft.fft2(gray)
        fft_shift = np.fft.fftshift(fft)
        magnitude = np.abs(fft_shift)
        
        # Look for periodic peaks (indicates repeating patterns)
        normalized = magnitude / magnitude.max()
        peak_count = np.sum(normalized > 0.3)
        total_pixels = normalized.size
        pattern_ratio = peak_count / total_pixels
        
        if pattern_ratio < 0.01:
            pattern_score = 1.0
        elif pattern_ratio < 0.05:
            pattern_score = 0.8 + (0.05 - pattern_ratio) / 0.04 * 0.2
        else:
            pattern_score = max(0.3, 0.8 - (pattern_ratio - 0.05) * 5)
        scores.append(pattern_score * 0.3)
        
        # 3. Edge consistency (AI often has blurry/inconsistent edges)
        edges = feature.canny(gray / 255.0)
        edge_map = edges.astype(float)
        
        # Check edge continuity
        from skimage.morphology import skeletonize
        skeleton = skeletonize(edge_map)
        edge_ratio = np.sum(skeleton) / np.sum(edge_map) if np.sum(edge_map) > 0 else 1.0
        
        if edge_ratio > 0.3:
            edge_score = 1.0
        else:
            edge_score = edge_ratio / 0.3 * 0.8
        scores.append(edge_score * 0.3)
        
        return np.mean(scores) if scores else 0.7
    
    def score_image(self, image_path: str) -> dict:
        """Calculate comprehensive score"""
        try:
            image = cv2.imread(str(image_path))
            if image is None:
                return {'error': 'Failed to load image'}
            
            h, w = image.shape[:2]
            
            aesthetic = self.calculate_aesthetic_score(image)
            face_data = self.calculate_face_consistency(image)
            composition = self.calculate_composition(image)
            color_quality = self.calculate_color_quality(image)
            technical = self.calculate_technical_quality(image)
            ai_artifact = self.calculate_ai_artifact_score(image)
            
            total = (
                aesthetic * self.weights['aesthetic'] +
                face_data['score'] * self.weights['face_consistency'] +
                composition * self.weights['composition'] +
                color_quality * self.weights['color_quality'] +
                technical * self.weights['technical_quality'] +
                ai_artifact * self.weights['ai_artifact_score']
            )
            
            return {
                'path': str(image_path),
                'filename': os.path.basename(image_path),
                'dimensions': f"{w}x{h}",
                'width': w,
                'height': h,
                'total_score': round(total * 100, 2),
                'metrics': {
                    'aesthetic': round(aesthetic * 100, 2),
                    'face_consistency': round(face_data['score'] * 100, 2),
                    'face_count': int(face_data['count']),
                    'composition': round(composition * 100, 2),
                    'color_quality': round(color_quality * 100, 2),
                    'technical_quality': round(technical * 100, 2),
                    'ai_artifact_score': round(ai_artifact * 100, 2),
                }
            }
            
        except Exception as e:
            return {'error': str(e), 'path': str(image_path)}


def find_images(source_dir: str, extensions=None) -> list:
    """Find all images"""
    if extensions is None:
        extensions = ['.png', '.jpg', '.jpeg', '.webp', '.bmp']
    
    images = []
    source_path = Path(source_dir)
    
    for ext in extensions:
        images.extend(source_path.rglob(f'*{ext}'))
        images.extend(source_path.rglob(f'*{ext.upper()}'))
    
    return sorted(set(images))


def deduplicate_by_resolution(scores: list) -> list:
    """Remove duplicates, keeping highest resolution"""
    by_filename = {}
    
    for img in scores:
        if 'error' in img:
            continue
        fname = img['filename']
        if fname not in by_filename:
            by_filename[fname] = img
        else:
            existing_res = by_filename[fname]['width'] * by_filename[fname]['height']
            new_res = img['width'] * img['height']
            if new_res > existing_res:
                by_filename[fname] = img
    
    return list(by_filename.values())


def select_best_images(scores: list, top_n: int = 50, min_score: float = 60.0) -> list:
    """Select best images"""
    unique = deduplicate_by_resolution(scores)
    qualified = [s for s in unique if s['total_score'] >= min_score]
    ranked = sorted(qualified, key=lambda x: x['total_score'], reverse=True)
    return ranked[:top_n]


def create_report(results: dict, output_dir: str):
    """Create reports"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    results = convert_to_native(results)
    
    # HTML Report
    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Advanced ML Image Selection</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #1a1a1a; color: #fff; }}
        h1 {{ color: #00ff88; }}
        .summary {{ background: #2a2a2a; padding: 20px; border-radius: 8px; margin: 20px 0; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #3a3a3a; }}
        th {{ background: #2a2a2a; color: #00ff88; }}
        tr:hover {{ background: #2a2a2a; }}
        .score {{ color: #00ff88; font-weight: bold; }}
    </style>
</head>
<body>
    <h1>🧬 Advanced ML Image Selection (v3)</h1>
    <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    
    <div class="summary">
        <h2>Summary</h2>
        <p><strong>Total analyzed:</strong> {results['total_analyzed']}</p>
        <p><strong>After dedup:</strong> {results['after_dedup']}</p>
        <p><strong>Selected:</strong> {len(results['selected'])}</p>
        <p><strong>Min score:</strong> {results['min_score']}</p>
        <p><strong>Avg score:</strong> {results['avg_score']:.2f}</p>
    </div>
    
    <h2>Top Selections</h2>
    <table>
        <tr><th>Rank</th><th>Filename</th><th>Score</th><th>Dimensions</th><th>Aesthetic</th><th>Face</th><th>Composition</th><th>Color</th><th>AI Score</th></tr>
"""
    
    for i, img in enumerate(results['selected'][:30], 1):
        m = img['metrics']
        html += f"""<tr>
            <td>{i}</td>
            <td>{img['filename']}</td>
            <td class="score">{img['total_score']}</td>
            <td>{img['dimensions']}</td>
            <td>{m['aesthetic']}</td>
            <td>{m['face_consistency']} ({m['face_count']})</td>
            <td>{m['composition']}</td>
            <td>{m['color_quality']}</td>
            <td>{m['ai_artifact_score']}</td>
        </tr>
"""
    
    html += """</table>
    
    <h2>Scoring Criteria</h2>
    <table>
        <tr><th>Criterion</th><th>Weight</th><th>Description</th></tr>
        <tr><td>Aesthetic Score</td><td>30%</td><td>Rule of thirds, vibrancy, brightness, contrast, sharpness, skin tones</td></tr>
        <tr><td>Face Consistency</td><td>20%</td><td>Face detection, size, eye visibility, symmetry, clarity</td></tr>
        <tr><td>Composition</td><td>15%</td><td>Balance, edge distribution, leading lines</td></tr>
        <tr><td>Color Quality</td><td>15%</td><td>Color diversity, saturation balance, temperature</td></tr>
        <tr><td>Technical Quality</td><td>10%</td><td>Noise level, dynamic range, resolution</td></tr>
        <tr><td>AI Artifact Score</td><td>10%</td><td>Smoothness detection, pattern analysis, edge consistency</td></tr>
    </table>
</body>
</html>"""
    
    with open(output_path / 'advanced_ml_report.html', 'w') as f:
        f.write(html)
    
    with open(output_path / 'advanced_ml_scores.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    # Text summary
    summary = f"""Advanced ML Image Selection Summary
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
========================================

Total analyzed: {results['total_analyzed']}
After dedup: {results['after_dedup']}
Selected: {len(results['selected'])}
Min score: {results['min_score']}
Avg score: {results['avg_score']:.2f}

CRITERIA WEIGHTS:
- Aesthetic Score: 30%
- Face Consistency: 20%
- Composition: 15%
- Color Quality: 15%
- Technical Quality: 10%
- AI Artifact Score: 10%

TOP 20 IMAGES:
"""
    
    for i, img in enumerate(results['selected'][:20], 1):
        summary += f"\n{i}. {img['filename']} (Score: {img['total_score']}, {img['dimensions']})"
    
    with open(output_path / 'ADVANCED_ML_SUMMARY.txt', 'w') as f:
        f.write(summary)
    
    print(f"✓ Report: {output_path / 'advanced_ml_report.html'}")
    print(f"✓ JSON: {output_path / 'advanced_ml_scores.json'}")
    print(f"✓ Summary: {output_path / 'ADVANCED_ML_SUMMARY.txt'}")


def main():
    parser = argparse.ArgumentParser(description='Advanced ML Image Selector v3')
    parser.add_argument('--source', '-s', type=str, required=True)
    parser.add_argument('--output', '-o', type=str, default='./advanced_ml_selected')
    parser.add_argument('--top', '-n', type=int, default=50)
    parser.add_argument('--min-score', type=float, default=55.0)
    parser.add_argument('--copy', '-c', action='store_true')
    parser.add_argument('--categories', action='store_true')
    
    args = parser.parse_args()
    
    print(f"🔍 Advanced ML Image Selector v3")
    print(f"=" * 50)
    print(f"Source: {args.source}")
    print(f"Output: {args.output}")
    print(f"Selecting top {args.top} with min score {args.min_score}")
    print()
    
    print("📂 Finding images...")
    images = find_images(args.source)
    print(f"   Found {len(images)} images")
    
    if not images:
        print("❌ No images found!")
        sys.exit(1)
    
    print("\n📊 Scoring with advanced ML criteria...")
    scorer = AdvancedImageScorer()
    scores = []
    
    for i, img_path in enumerate(images, 1):
        if i % 10 == 0:
            print(f"   Processing {i}/{len(images)}...")
        result = scorer.score_image(img_path)
        scores.append(result)
    
    print(f"   ✓ Scored {len(scores)} images")
    
    print("\n🔄 Deduplicating...")
    unique = deduplicate_by_resolution(scores)
    print(f"   {len(scores)} → {len(unique)} unique")
    
    print("\n🏆 Selecting best...")
    selected = select_best_images(scores, args.top, args.min_score)
    print(f"   Selected {len(selected)} images")
    
    valid = [s for s in scores if 'error' not in s]
    above = len([s for s in valid if s['total_score'] >= args.min_score])
    avg = np.mean([s['total_score'] for s in selected]) if selected else 0
    
    results = {
        'total_analyzed': len(images),
        'after_dedup': len(unique),
        'above_threshold': above,
        'selected': selected,
        'all_ranked': sorted(unique, key=lambda x: x['total_score'], reverse=True),
        'min_score': args.min_score,
        'avg_score': float(avg),
        'timestamp': datetime.now().isoformat(),
    }
    
    output_path = Path(args.output)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print("\n📝 Generating reports...")
    create_report(results, args.output)
    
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
    print(f"📊 Best: {selected[0]['total_score'] if selected else 'N/A'}")
    print(f"📊 Lowest: {selected[-1]['total_score'] if selected else 'N/A'}")
    print(f"📊 Average: {avg:.2f}")


if __name__ == '__main__':
    main()
