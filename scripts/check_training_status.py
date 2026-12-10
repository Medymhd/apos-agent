# ============================================================================
# TRAINING STATUS CHECKER - Run this if screen goes blank!
# ============================================================================

import os
import torch

print("=" * 80)
print("🔍 TRAINING STATUS CHECK")
print("=" * 80)

# Check GPU
print(f"\n📊 GPU Status:")
print(f"   Available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    gpu_mem = torch.cuda.memory_allocated() / 1e9
    gpu_total = torch.cuda.get_device_properties(0).total_memory / 1e9
    print(f"   GPU: {gpu_name}")
    print(f"   Memory: {gpu_mem:.1f}/{gpu_total:.1f} GB")
    if gpu_mem > 1.0:
        print(f"   ✅ GPU ACTIVE - Training is running!")
    else:
        print(f"   ⚠️  GPU idle - Training may have finished or crashed")

# Check output files
print(f"\n📁 Output Files:")
output_dir = "/kaggle/working/luna_z_final_training/output"
if os.path.exists(output_dir):
    files = sorted(os.listdir(output_dir))
    if files:
        print(f"   ✅ Found {len(files)} file(s):")
        for f in files:
            path = os.path.join(output_dir, f)
            size = os.path.getsize(path) / 1024 / 1024
            mtime = time.ctime(os.path.getmtime(path))
            print(f"      - {f} ({size:.1f} MB, {mtime})")
    else:
        print(f"   📁 Output directory exists but empty (training just started)")
else:
    print(f"   ❌ Output directory not found")

# Check training script
print(f"\n📄 Training Script:")
if os.path.exists("/kaggle/working/train_zimage_diffusers.py"):
    print(f"   ✅ Training script exists")
else:
    print(f"   ❌ Training script not found")

# Check keepalive
print(f"\n💚 Keep-Alive:")
if os.path.exists("/kaggle/working/.keepalive"):
    with open("/kaggle/working/.keepalive", "r") as f:
        last_update = float(f.read())
    age = time.time() - last_update
    print(f"   ✅ Last update: {age:.0f} seconds ago")
else:
    print(f"   ⚠️  No keepalive file (normal if just started)")

print("\n" + "=" * 80)
print("💡 TIP: If training is running but screen is blank,")
print("   just REFRESH the page - Kaggle will reconnect!")
print("=" * 80)
