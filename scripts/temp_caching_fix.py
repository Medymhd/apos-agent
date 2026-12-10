# Cache all prompt embeddings BEFORE enabling offload
print(f"\n📝 Caching prompt embeddings (one-time)...")
cached_embeddings = []

for i, caption in enumerate(captions):
    with torch.no_grad():
        # Encode prompt while model is fully loaded
        prompt_embeds, pooled_prompt_embeds = pipe.encode_prompt(
            prompt=caption,
            device="cuda",
        )
        cached_embeddings.append((prompt_embeds.cpu(), pooled_prompt_embeds.cpu()))
    
    if (i + 1) % 10 == 0:
        print(f"   Cached {i + 1}/{len(captions)} prompts...")

print(f"   ✅ All {len(cached_embeddings)} prompts cached!")