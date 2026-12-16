#!/usr/bin/env python3
"""
Qwen2.x merged checkpoints often save lm_head.weight duplicate of embed_tokens.
convert_hf_to_gguf then emits duplicate output.weight; Ollama 0.40 rejects the GGUF.

Run after merge-p1-zt-lora.example.py, before convert_hf_to_gguf.py:

  python scripts/fix-merged-qwen-for-gguf.example.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MERGED = ROOT / "storage" / "hf-merged" / "p1-zt-merged"
LM_HEAD = "lm_head.weight"


def main() -> int:
    if not MERGED.is_dir():
        raise SystemExit(f"Missing {MERGED}")

    config_path = MERGED / "config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    config["tie_word_embeddings"] = True
    config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    print("Set tie_word_embeddings=true in config.json", flush=True)

    index_path = MERGED / "model.safetensors.index.json"
    if not index_path.is_file():
        print("No sharded index; skipping lm_head removal.", flush=True)
        return 0

    from safetensors.torch import load_file, save_file

    index = json.loads(index_path.read_text(encoding="utf-8"))
    weight_map: dict[str, str] = index["weight_map"]
    if LM_HEAD not in weight_map:
        print(f"{LM_HEAD} not in index (already OK).", flush=True)
        return 0

    shard_name = weight_map.pop(LM_HEAD)
    shard_path = MERGED / shard_name
    tensors = dict(load_file(str(shard_path)))
    if LM_HEAD in tensors:
        del tensors[LM_HEAD]
        save_file(tensors, str(shard_path))
        print(f"Removed {LM_HEAD} from {shard_name}", flush=True)

    index["weight_map"] = weight_map
    total = sum(int(v) for v in index.get("metadata", {}).get("total_size", "0").split(",")) if False else None
    if "metadata" in index and "total_size" in index["metadata"]:
        pass
    index_path.write_text(json.dumps(index, indent=2), encoding="utf-8")
    print("Updated model.safetensors.index.json", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())