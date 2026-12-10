import os
# Quick diagnostic - check the EXACT transformer signature
import torch
from diffusers import ZImagePipeline

HF_TOKEN = os.environ.get("HF_TOKEN", "")

print("Loading Z-Image-Turbo pipeline...")
pipe = ZImagePipeline.from_pretrained(
    "Tongyi-MAI/Z-Image-Turbo",
    torch_dtype=torch.bfloat16,
    token=HF_TOKEN,
)

print("\n" + "="*80)
print("ZImageTransformer2DModel.forward() SIGNATURE:")
print("="*80)

import inspect
sig = inspect.signature(pipe.transformer.forward)
print(f"\nParameters:\n")
for name, param in sig.parameters.items():
    if param.default is inspect.Parameter.empty:
        print(f"  - {name} (REQUIRED)")
    else:
        print(f"  - {name} = {param.default}")

print("\n" + "="*80)
print("\nCopy these parameter names into your training script!")
