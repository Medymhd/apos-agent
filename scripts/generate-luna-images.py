#!/usr/bin/env python3
"""
Luna Vega Image Generator - SeaArt.ai Automation
Generates 100+ consistent portrait images for AI influencer brand

Usage: python3 generate-luna-images.py
"""

import subprocess
import time
import os
from pathlib import Path

# Configuration
SEAART_URL = "https://www.seaart.ai"
OUTPUT_DIR = Path("/home/medy/Documents/apos-agent/assets/luna-vega-images")
SAMPLE_IMAGES = [
    "/home/medy/Downloads/persona images/014315c6ffbf140479c58d6eb2edede5.png",
    "/home/medy/Downloads/persona images/0ef9054b8b83c949d8e83b056e6feb7e.png"
]

# Create output directory
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("🌙 Luna Vega Image Generator")
print("=" * 50)
print(f"Output Directory: {OUTPUT_DIR}")
print(f"Sample Images: {len(SAMPLE_IMAGES)}")
print()

# Launch Firefox
print("🦊 Launching Firefox...")
firefox_process = subprocess.Popen(
    ["firefox", "--new-instance", SEAART_URL],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)

time.sleep(5)  # Wait for browser to load

print("""
✅ Firefox launched with SeaArt.ai

📋 MANUAL STEPS REQUIRED (Browser automation unavailable):

Since full browser automation isn't available, follow these steps:

1. SIGN UP / LOG IN to SeaArt.ai
   - Use: lunavega.business@protonmail.com
   - Complete email verification if new account

2. CLAIM FREE CREDITS
   - Click profile icon → Credits/Tasks
   - Complete daily tasks (~100 credits)

3. NAVIGATE TO AI CREATE
   - Click "AI Create" or "Generate" button
   - Select "Text to Image"

4. COPY THIS PROMPT (Ctrl+C, Ctrl+V):

--- BEGIN PROMPT ---
professional portrait photography, beautiful 24-year-old woman, 
Mediterranean features, symmetrical face, large almond-shaped hazel eyes, 
full natural pink lips, high cheekbones, defined jawline, 
long wavy dark brown hair cascading over shoulders, 
flawless skin with natural texture, subtle makeup, 
studio lighting, softbox, 85mm lens, f/1.8 depth of field, 
photorealistic, 8k ultra detailed, shot on Sony A7R IV, 
purple and rose gold color grading, influencer aesthetic, 
confident mysterious expression, looking directly at camera, 
modern minimalist background
--- END PROMPT ---

5. NEGATIVE PROMPT:
deformed, distorted, asymmetrical, blurry, low quality, cartoon, anime, 
painting, drawing, plastic skin, oversaturated, weird lighting, 
multiple faces, bad anatomy, extra fingers, mutated hands

6. SETTINGS:
   - Model: Realistic Vision V6.0 B1 OR MajicMix Realistic
   - Size: 1024x1536 (portrait)
   - Steps: 35-40
   - CFG Scale: 7.5
   - Sampler: DPM++ 2M Karras
   - Batch Count: 4 (or max free tier allows)

7. CLICK GENERATE
   - Wait ~30 seconds for results
   - Right-click each good image → Save As
   - Save to: {OUTPUT_DIR}
   - Filename format: luna_base_001.png, luna_base_002.png, etc.

8. REPEAT 25-30 TIMES
   - Generate 100+ total images
   - Don't delete variations - save all that look decent
   - Takes ~30-40 minutes total

9. SELECT BEST 15-20
   - Look for consistent face across images
   - No artifacts, professional quality
   - Same person in all selected images

==================================================

🎯 GOAL: 100+ images generated, 15-20 perfect ones selected

💡 TIP: If images aren't consistent enough:
   - Adjust prompt slightly (add more specific features)
   - Try different model (ChilloutMix, EpicRealism)
   - Use Image-to-Image with your best result as reference

⏰ ESTIMATED TIME: 45-60 minutes

Once done, I'll help you train a LoRA on the best 15-20 images!

Press Ctrl+C in this terminal when you've finished generating images.
""")

# Keep script running
try:
    firefox_process.wait()
except KeyboardInterrupt:
    print("\n\n✅ Generation session ended")
    print(f"Check your images in: {OUTPUT_DIR}")
    print("\nNext step: Train LoRA on best 15-20 images")
