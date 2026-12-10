# ============================================================================
# MONITOR TRAINING - Run this in a NEW cell to watch progress
# Screen won't blank because this just reads a file!
# ============================================================================

import time, os

print("=" * 80)
print("📊 TRAINING MONITOR")
print("=" * 80)

log_file = "/kaggle/working/training.log"
output_dir = "/kaggle/working/luna_z_final_training/output"

# Check if training is running
import subprocess
result = subprocess.run(["pgrep", "-f", "train_zimage"], capture_output=True, text=True)
if result.returncode == 0:
    print(f"\\n✅ Training is RUNNING (PID: {result.stdout.strip()})")
else:
    print(f"\\n⚠️  Training not running (may have completed)")

# Show last lines of log
print(f"\\n📄 Last 15 lines of log:")
print("=" * 80)
if os.path.exists(log_file):
    result = subprocess.run(["tail", "-15", log_file], capture_output=True, text=True)
    print(result.stdout)
else:
    print("Log file not found yet")
print("=" * 80)

# Check output files
print(f"\\n📁 Output files:")
print("=" * 80)
if os.path.exists(output_dir):
    files = sorted(os.listdir(output_dir))
    if files:
        for f in files:
            path = os.path.join(output_dir, f)
            size = os.path.getsize(path) / 1024 / 1024
            print(f"   ✅ {f} ({size:.1f} MB)")
    else:
        print("   (empty - training just started)")
else:
    print("   (output directory not created yet)")
print("=" * 80)

print("\\n💡 To watch LIVE progress, run this in a NEW cell:")
print("   !tail -f /kaggle/working/training.log")
print("\\n   (Press Ctrl+C to stop watching)")
