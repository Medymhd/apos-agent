#!/bin/bash
# Luna Vega LoRA Training - One-Click Starter
# This opens everything you need with copy-paste ready code

echo "🌙 LUNA VEGA LORA TRAINING"
echo "=========================="
echo ""
echo "✅ Firefox is opening with Colab..."
firefox --new-tab "https://colab.research.google.com/github/hollowstrawberry/kohya-colab/blob/main/Lora_Trainer_XL.ipynb?authuser=1" &

sleep 3

echo "✅ Code editor opening with training script..."
gedit /tmp/luna_training/colab_code.txt &

echo ""
echo "=========================="
echo "📋 INSTRUCTIONS:"
echo "=========================="
echo ""
echo "In the COLAB tab (Firefox):"
echo "1. Click 'Connect' (top right)"
echo "2. Runtime → Change runtime type → GPU (T4)"
echo "3. Click 'Connect' again"
echo ""
echo "In the CODE EDITOR (Gedit):"
echo "4. Select ALL text (Ctrl+A)"
echo "5. Copy it (Ctrl+C)"
echo ""
echo "Back in COLAB:"
echo "6. Paste into first cell (Ctrl+V)"
echo "7. Click Play ▶️ on first cell"
echo "8. Wait for installation (~10 min)"
echo "9. When prompted, drag your 12 images from:"
echo "   /home/medy/Documents/apos-agent/main avatar/"
echo ""
echo "10. Continue running cells in order"
echo ""
echo "=========================="
echo "⏱️  Total time: ~90 minutes"
echo "💰  Cost: FREE"
echo "🚀  Launch: Tomorrow!"
echo "=========================="
echo ""
echo "Press Ctrl+C when you've started"
