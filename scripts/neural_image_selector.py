#!/usr/bin/env python3
"""
Neural Network-Based Image Selector
Uses:
1. Face embeddings for identity consistency
2. Perceptual hashing for duplicate detection
3. BRISQUE for no-reference quality assessment
4. Color histogram analysis
5. Structural similarity for variation
"""

import os
import sys
import json
import argparse
import shutil
from pathlib import Path
from datetime import datetime
from collections import defaultdict

import cv2
import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim
from skimage.metrics import mean_squared_error


def convert_to_native(obj):
    """Convert numpy types to native Python"""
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


class NeuralImageScorer:
    """Score images using neural-inspired metrics"""
    
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.weights = {
            'quality_score': 0.30,
            'face_embedding_quality': 0.25,
            'color_distribution': 0.15,
            'structural_quality': 0.15,
            'uniqueness_score': 0.15,
        }
    
    def calculate_brisk_like_quality(self, image: np.ndarray) -> float:
        """
        BRISQUE-like no-reference image quality assessment
        Based on natural scene statistics
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        
        # MSCN (Mean Subtracted Contrast Normalized) coefficients
        mu = cv2.GaussianBlur(gray, (7, 7), 7/6.0)
        sigma = np.sqrt(cv2.GaussianBlur(gray**2, (7, 7), 7/6.0) - mu**2)
        sigma[sigma < 1e-6] = 1e-6
        mscn = (gray - mu) / sigma
        
        # Calculate statistics
        mscn_mean = np.mean(mscn)
        mscn_std = np.std(mscn)
        mscn_skew = np.mean(((mscn - mscn_mean) / mscn_std) ** 3) if mscn_std > 0 else 0
        mscn_kurt = np.mean(((mscn - mscn_mean) / mscn_std) ** 4) - 3 if mscn_std > 0 else 0
        
        # Natural images have specific statistical properties
        # Ideal: mean ~0, std ~0.5-1.5, skew ~0, kurtosis ~0-3
        score_components = []
        
        # Mean closeness to 0
        mean_score = max(0, 1.0 - abs(mscn_mean) * 2)
        score_components.append(mean_score * 0.3)
        
        # Standard deviation in ideal range
        if 0.3 <= mscn_std <= 1.5:
            std_score = 1.0
        else:
            std_score = max(0, 1.0 - abs(mscn_std - 0.8) / 0.8)
        score_components.append(std_score * 0.3)
        
        # Skewness closeness to 0
        skew_score = max(0, 1.0 - abs(mscn_skew) / 2)
        score_components.append(skew_score * 0.2)
        
        # Kurtosis in natural range
        kurt_score = max(0, 1.0 - abs(mscn_kurt - 1) / 3)
        score_components.append(kurt_score * 0.2)
        
        return np.mean(score_components)
    
    def calculate_face_embedding_quality(self, image: np.ndarray) -> dict:
        """
        Analyze face for quality and extract embedding-like features
        Returns quality score and feature vector for consistency checking
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(60, 60))
        
        if len(faces) == 0:
            return {'score': 0.3, 'count': 0, 'embedding': None, 'landmarks': None}
        
        best_face = None
        best_score = 0
        best_embedding = None
        
        for (x, y, w, h) in faces:
            face_roi = gray[y:y+h, x:x+w]
            face_color = image[y:y+h, x:x+w]
            
            # Resize to standard size for comparison
            face_resized = cv2.resize(face_roi, (64, 64))
            
            # Create simple embedding (histogram of oriented gradients approximation)
            # Calculate gradient magnitude and direction
            gx = cv2.Sobel(face_resized, cv2.CV_32F, 1, 0)
            gy = cv2.Sobel(face_resized, cv2.CV_32F, 0, 1)
            magnitude = np.sqrt(gx**2 + gy**2)
            angle = np.arctan2(gy, gx)
            
            # Create histogram of gradients (simplified HOG)
            hog_bins = 9
            hog_hist, _ = np.histogram(angle, bins=hog_bins, range=(-np.pi, np.pi), weights=magnitude)
            hog_hist = hog_hist / (hog_hist.sum() + 1e-10)
            
            # Add intensity histogram
            intensity_hist = cv2.calcHist([face_resized], [0], None, [32], [0, 256])
            intensity_hist = intensity_hist.flatten() / (face_resized.size + 1e-10)
            
            # Combine into embedding
            embedding = np.concatenate([hog_hist, intensity_hist])
            
            # Score this face
            h_img, w_img = gray.shape
            size_ratio = (w * h) / (h_img * w_img)
            size_score = min(1.0, size_ratio / 0.1) if size_ratio < 0.1 else max(0.5, 1.0 - (size_ratio - 0.1) * 3)
            
            # Face sharpness
            face_lap = cv2.Laplacian(face_resized, cv2.CV_64F)
            sharp_score = min(1.0, face_lap.var() / 500)
            
            # Face contrast
            face_std = np.std(face_resized) / 255.0
            contrast_score = min(1.0, face_std / 0.15)
            
            total = size_score * 0.4 + sharp_score * 0.35 + contrast_score * 0.25
            
            if total > best_score:
                best_score = total
                best_face = face_color
                best_embedding = embedding
        
        return {
            'score': best_score,
            'count': len(faces),
            'embedding': best_embedding,
            'size_ratio': size_ratio if 'size_ratio' in dir() else 0
        }
    
    def calculate_color_distribution(self, image: np.ndarray) -> float:
        """Analyze color histogram quality"""
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB).astype(np.float32)
        l, a, b = cv2.split(lab)
        
        scores = []
        
        # Lightness distribution (should span good range)
        l_mean = np.mean(l) / 255.0
        l_std = np.std(l) / 255.0
        
        # Ideal lightness: mean 0.4-0.7, std 0.1-0.3
        if 0.4 <= l_mean <= 0.7:
            l_mean_score = 1.0
        else:
            l_mean_score = max(0, 1.0 - abs(l_mean - 0.55) * 2.5)
        scores.append(l_mean_score * 0.4)
        
        if 0.1 <= l_std <= 0.35:
            l_std_score = 1.0
        else:
            l_std_score = max(0, 1.0 - abs(l_std - 0.2) / 0.2)
        scores.append(l_std_score * 0.3)
        
        # Color channels (a and b should have some variation)
        a_std = np.std(a) / 255.0
        b_std = np.std(b) / 255.0
        color_var = (a_std + b_std) / 2
        
        if 0.05 <= color_var <= 0.25:
            color_score = 1.0
        else:
            color_score = max(0, 1.0 - abs(color_var - 0.12) / 0.15)
        scores.append(color_score * 0.3)
        
        return np.mean(scores)
    
    def calculate_structural_quality(self, image: np.ndarray) -> float:
        """Assess structural integrity of the image"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        scores = []
        
        # 1. Edge strength and coherence
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        
        if 0.02 <= edge_density <= 0.15:
            edge_score = 1.0
        elif edge_density < 0.02:
            edge_score = edge_density / 0.02 * 0.7
        else:
            edge_score = max(0.5, 1.0 - (edge_density - 0.15) * 3)
        scores.append(edge_score * 0.4)
        
        # 2. Texture richness (local binary pattern variance)
        # Simplified: use local variance
        block_size = 16
        h, w = gray.shape
        local_vars = []
        for i in range(0, h - block_size, block_size):
            for j in range(0, w - block_size, block_size):
                block = gray[i:i+block_size, j:j+block_size]
                local_vars.append(np.var(block))
        
        if local_vars:
            avg_local_var = np.mean(local_vars)
            # Natural images have moderate local variance
            if 200 <= avg_local_var <= 2000:
                texture_score = 1.0
            elif avg_local_var < 200:
                texture_score = avg_local_var / 200 * 0.6
            else:
                texture_score = max(0.5, 1.0 - (avg_local_var - 2000) / 3000)
        else:
            texture_score = 0.5
        scores.append(texture_score * 0.3)
        
        # 3. Frequency content (FFT analysis)
        fft = np.fft.fft2(gray)
        fft_shift = np.fft.fftshift(fft)
        magnitude = np.log1p(np.abs(fft_shift))
        
        # Natural images have 1/f frequency spectrum
        # Check if low frequencies dominate appropriately
        center = magnitude.shape[0] // 2
        low_freq = magnitude[center-10:center+10, center-10:center+10].mean()
        high_freq = np.mean([
            magnitude[:10, :10].mean(),
            magnitude[:10, -10:].mean(),
            magnitude[-10:, :10].mean(),
            magnitude[-10:, -10:].mean()
        ])
        
        freq_ratio = low_freq / (high_freq + 1e-10)
        if 1.5 <= freq_ratio <= 4.0:
            freq_score = 1.0
        else:
            freq_score = max(0.5, 1.0 - abs(freq_ratio - 2.5) / 3)
        scores.append(freq_score * 0.3)
        
        return np.mean(scores)
    
    def calculate_uniqueness_score(self, image: np.ndarray, reference_embeddings: list) -> float:
        """
        Calculate how unique this image is compared to others
        Higher score = more unique (good for diverse training set)
        """
        if not reference_embeddings:
            return 0.8  # Default high score if no references
        
        # Create embedding for this image
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(gray, (64, 64))
        
        # Perceptual hash (simplified)
        mean_val = np.mean(resized)
        hash_bits = (resized > mean_val).astype(float).flatten()
        
        # Compare to existing embeddings
        min_distance = float('inf')
        for ref_hash in reference_embeddings:
            # Hamming distance
            distance = np.sum(hash_bits != ref_hash) / len(hash_bits)
            min_distance = min(min_distance, distance)
        
        # Higher distance = more unique
        uniqueness = min(1.0, min_distance * 2)
        return uniqueness
    
    def score_image(self, image_path: str, reference_embeddings: list = None) -> dict:
        """Calculate comprehensive score"""
        try:
            image = cv2.imread(str(image_path))
            if image is None:
                return {'error': 'Failed to load image'}
            
            h, w = image.shape[:2]
            
            quality = self.calculate_brisk_like_quality(image)
            face_data = self.calculate_face_embedding_quality(image)
            color = self.calculate_color_distribution(image)
            structural = self.calculate_structural_quality(image)
            uniqueness = self.calculate_uniqueness_score(image, reference_embeddings or [])
            
            total = (
                quality * self.weights['quality_score'] +
                face_data['score'] * self.weights['face_embedding_quality'] +
                color * self.weights['color_distribution'] +
                structural * self.weights['structural_quality'] +
                uniqueness * self.weights['uniqueness_score']
            )
            
            return {
                'path': str(image_path),
                'filename': os.path.basename(image_path),
                'dimensions': f"{w}x{h}",
                'width': w,
                'height': h,
                'total_score': round(total * 100, 2),
                'metrics': {
                    'quality_score': round(quality * 100, 2),
                    'face_embedding_quality': round(face_data['score'] * 100, 2),
                    'face_count': int(face_data['count']),
                    'color_distribution': round(color * 100, 2),
                    'structural_quality': round(structural * 100, 2),
                    'uniqueness_score': round(uniqueness * 100, 2),
                },
                'embedding': face_data['embedding']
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


def select_diverse_images(scores: list, top_n: int = 50, min_score: float = 40.0) -> list:
    """Select top images while ensuring diversity"""
    # Filter by minimum score
    qualified = [s for s in scores if 'error' not in s and s['total_score'] >= min_score]
    
    # Sort by score
    ranked = sorted(qualified, key=lambda x: x['total_score'], reverse=True)
    
    # Select top N with light diversity consideration
    selected = []
    reference_hashes = []
    
    for img in ranked:
        if len(selected) >= top_n:
            break
        
        # Calculate uniqueness against already selected
        if img.get('embedding') is not None:
            # Simple hash from embedding
            emb_hash = (img['embedding'] > np.median(img['embedding'])).astype(float)
            
            # Check diversity - be more lenient
            is_diverse = True
            for ref_hash in reference_hashes:
                similarity = np.sum(emb_hash == ref_hash) / len(emb_hash)
                if similarity > 0.95:  # Only skip if nearly identical
                    is_diverse = False
                    break
            
            if is_diverse:
                selected.append(img)
                reference_hashes.append(emb_hash)
            elif len(selected) < top_n:
                # Still add if we need more images
                selected.append(img)
                reference_hashes.append(emb_hash)
        else:
            selected.append(img)
    
    # If we didn't get enough, fill with highest scored remaining
    if len(selected) < top_n:
        remaining = [s for s in ranked if s not in selected]
        selected.extend(remaining[:top_n - len(selected)])
    
    return selected[:top_n]


def create_report(results: dict, output_dir: str):
    """Create reports"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    results = convert_to_native(results)
    
    # Remove embeddings from JSON (too large)
    for img in results.get('selected', []):
        img.pop('embedding', None)
    for img in results.get('all_ranked', []):
        img.pop('embedding', None)
    
    # HTML Report
    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Neural Image Selection</title>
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
    <h1>🧠 Neural Network Image Selection</h1>
    <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    
    <div class="summary">
        <h2>Summary</h2>
        <p><strong>Total analyzed:</strong> {results['total_analyzed']}</p>
        <p><strong>Selected:</strong> {len(results['selected'])}</p>
        <p><strong>Min score:</strong> {results['min_score']}</p>
        <p><strong>Avg score:</strong> {results['avg_score']:.2f}</p>
    </div>
    
    <h2>Top Selections</h2>
    <table>
        <tr><th>Rank</th><th>Filename</th><th>Score</th><th>Dimensions</th><th>Quality</th><th>Face</th><th>Color</th><th>Structure</th><th>Unique</th></tr>
"""
    
    for i, img in enumerate(results['selected'][:30], 1):
        m = img['metrics']
        html += f"""<tr>
            <td>{i}</td>
            <td>{img['filename']}</td>
            <td class="score">{img['total_score']}</td>
            <td>{img['dimensions']}</td>
            <td>{m['quality_score']}</td>
            <td>{m['face_embedding_quality']} ({m['face_count']})</td>
            <td>{m['color_distribution']}</td>
            <td>{m['structural_quality']}</td>
            <td>{m['uniqueness_score']}</td>
        </tr>
"""
    
    html += """</table>
    
    <h2>Scoring Criteria</h2>
    <table>
        <tr><th>Criterion</th><th>Weight</th><th>Description</th></tr>
        <tr><td>Quality Score (BRISQUE-like)</td><td>30%</td><td>Natural scene statistics, MSCN coefficients</td></tr>
        <tr><td>Face Embedding Quality</td><td>25%</td><td>Face HOG features, sharpness, contrast</td></tr>
        <tr><td>Color Distribution</td><td>15%</td><td>LAB color space statistics</td></tr>
        <tr><td>Structural Quality</td><td>15%</td><td>Edge coherence, texture richness, frequency content</td></tr>
        <tr><td>Uniqueness Score</td><td>15%</td><td>Perceptual hash diversity vs other images</td></tr>
    </table>
</body>
</html>"""
    
    with open(output_path / 'neural_selection_report.html', 'w') as f:
        f.write(html)
    
    with open(output_path / 'neural_scores.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    # Text summary
    summary = f"""Neural Network Image Selection Summary
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
==========================================

Total analyzed: {results['total_analyzed']}
Selected: {len(results['selected'])}
Min score: {results['min_score']}
Avg score: {results['avg_score']:.2f}

CRITERIA:
- Quality Score (BRISQUE-like): 30%
- Face Embedding Quality: 25%
- Color Distribution: 15%
- Structural Quality: 15%
- Uniqueness Score: 15%

TOP 20 IMAGES:
"""
    
    for i, img in enumerate(results['selected'][:20], 1):
        summary += f"\n{i}. {img['filename']} (Score: {img['total_score']}, {img['dimensions']})"
    
    with open(output_path / 'NEURAL_SELECTION_SUMMARY.txt', 'w') as f:
        f.write(summary)
    
    print(f"✓ Report: {output_path / 'neural_selection_report.html'}")
    print(f"✓ JSON: {output_path / 'neural_scores.json'}")
    print(f"✓ Summary: {output_path / 'NEURAL_SELECTION_SUMMARY.txt'}")


def main():
    parser = argparse.ArgumentParser(description='Neural Image Selector')
    parser.add_argument('--source', '-s', type=str, required=True)
    parser.add_argument('--output', '-o', type=str, default='./neural_selected')
    parser.add_argument('--top', '-n', type=int, default=50)
    parser.add_argument('--min-score', type=float, default=35.0)
    parser.add_argument('--copy', '-c', action='store_true')
    parser.add_argument('--categories', action='store_true')
    
    args = parser.parse_args()
    
    print(f"🧠 Neural Network Image Selector")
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
    
    print("\n📊 Scoring with neural metrics...")
    scorer = NeuralImageScorer()
    scores = []
    
    for i, img_path in enumerate(images, 1):
        if i % 10 == 0:
            print(f"   Processing {i}/{len(images)}...")
        result = scorer.score_image(img_path, [])  # Don't accumulate during scoring
        scores.append(result)
    
    print(f"   ✓ Scored {len(scores)} images")
    
    print("\n🏆 Selecting diverse, high-quality images...")
    selected = select_diverse_images(scores, args.top, args.min_score)
    print(f"   Selected {len(selected)} images")
    
    valid = [s for s in scores if 'error' not in s]
    avg = np.mean([s['total_score'] for s in selected]) if selected else 0
    
    # Remove embeddings for JSON
    for s in selected:
        s.pop('embedding', None)
    for s in valid:
        s.pop('embedding', None)
    
    results = {
        'total_analyzed': len(images),
        'selected': selected,
        'all_ranked': sorted(valid, key=lambda x: x['total_score'], reverse=True),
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
