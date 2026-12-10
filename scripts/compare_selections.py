#!/usr/bin/env python3
"""Compare two ML selection methods and find differences"""

import json
from pathlib import Path

# Load both selections
with open('ml_selected_final/ml_scores.json') as f:
    method1 = json.load(f)

with open('advanced_ml_top70/advanced_ml_scores.json') as f:
    method2 = json.load(f)

# Get filenames
m1_files = {img['filename']: img for img in method1['selected']}
m2_files = {img['filename']: img for img in method2['selected']}

m1_set = set(m1_files.keys())
m2_set = set(m2_files.keys())

# Find overlaps and differences
both = m1_set & m2_set
only_m1 = m1_set - m2_set
only_m2 = m2_set - m1_set

print("=" * 60)
print("ML SELECTION METHOD COMPARISON")
print("=" * 60)
print(f"\nMethod 1 (Basic ML): {len(method1['selected'])} images")
print(f"Method 2 (Advanced ML): {len(method2['selected'])} images")
print(f"\n✅ In BOTH selections: {len(both)} ({len(both)/len(m1_set)*100:.1f}%)")
print(f"📁 Only in Method 1: {len(only_m1)}")
print(f"📁 Only in Method 2: {len(only_m2)}")

print("\n" + "=" * 60)
print("TOP 10 COMPARISON")
print("=" * 60)

print("\n📊 Method 1 (Basic ML - Sharpness/Face focused):")
for i, img in enumerate(method1['selected'][:10], 1):
    print(f"  {i}. {img['filename']} (Score: {img['total_score']})")

print("\n🎨 Method 2 (Advanced ML - Aesthetic/Composition focused):")
for i, img in enumerate(method2['selected'][:10], 1):
    print(f"  {i}. {img['filename']} (Score: {img['total_score']})")

print("\n" + "=" * 60)
print("UNIQUE TO METHOD 2 (Advanced ML)")
print("=" * 60)
for fname in list(only_m2)[:15]:
    img = m2_files[fname]
    m = img['metrics']
    print(f"\n{fname}")
    print(f"  Score: {img['total_score']} | {img['dimensions']}")
    print(f"  Aesthetic: {m['aesthetic']} | Face: {m['face_consistency']} | Composition: {m['composition']}")

print("\n" + "=" * 60)
print("RECOMMENDATION")
print("=" * 60)
print("""
For LoRA training, consider using:
1. Images that appear in BOTH selections (highest confidence)
2. Supplement with top picks from Method 2 for variety
3. Method 2 is better for aesthetic quality
4. Method 1 is better for technical sharpness

Best approach: Use Method 2 selections, but verify faces manually
""")
