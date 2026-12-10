#!/bin/bash
# ============================================================================
# LUNA VEGA - Upload Training Data to Google Drive for Colab
# ============================================================================

echo "🧬 LUNA VEGA - Preparing data for Colab training"
echo ""

# Check if rclone is available (recommended for Google Drive sync)
if command -v rclone &> /dev/null; then
    echo "✅ rclone found - recommended for Drive sync"
    echo ""
    echo "To sync your training data to Google Drive:"
    echo "  1. Configure rclone: rclone config"
    echo "  2. Add a 'gdrive' remote (Google Drive)"
    echo "  3. Run: rclone sync /home/medy/Documents/apos-agent/lora_training_data gdrive:luna_vega_project/lora_training_data"
    echo "  4. Run: rclone sync /home/medy/Documents/apos-agent/final_ranked_images gdrive:luna_vega_project/final_ranked_images"
    echo ""
else
    echo "⚠️  rclone not found. Install with: sudo apt install rclone"
    echo ""
    echo "Alternative: Manually upload these folders to Google Drive → luna_vega_project/"
    echo "  - lora_training_data/"
    echo "  - final_ranked_images/"
    echo ""
fi

echo "📁 Required folder structure in Google Drive:"
echo "  Google Drive/"
echo "  └── luna_vega_project/"
echo "      ├── lora_training_data/"
echo "      │   ├── manifest.json"
echo "      │   └── kohya_config.json"
echo "      ├── final_ranked_images/"
echo "      │   ├── luna_00001.png"
echo "      │   ├── luna_00001.txt"
echo "      │   └── ... (all 48 images + captions)"
echo "      └── lora_checkpoints/  (will be created automatically)"
echo ""
echo "📓 Notebook location:"
echo "  /home/medy/Documents/apos-agent/scripts/LUNA_VEGA_LORA_COLAB.ipynb"
echo ""
echo "Next steps:"
echo "  1. Upload data to Google Drive (see above)"
echo "  2. Open LUNA_VEGA_LORA_COLAB.ipynb in VS Code"
echo "  3. Select Colab kernel (Cmd+Shift+P → Python: Select Interpreter → Google Colab)"
echo "  4. Run cells sequentially"
echo ""
