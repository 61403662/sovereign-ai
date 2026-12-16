#!/usr/bin/env python3
"""
Qwen2.x merged checkpoints often save lm_head.weight duplicate of embed_tokens.
convert_hf_to_gguf then emits duplicate output.weight; Ollama 0.40 rejects the GGUF.

Does NOT mutate storage/hf-merged/p1-zt-merged (keep that for HF verify).
Writes a GGUF-export copy with lm_head removed:

  storage/hf-merged/p1-zt-gguf-export

Run after verify-merged-p1-zt-probe passes, before convert_hf_to_gguf.py:

  python scripts/fix-merged-qwen-for-gguf.example.py
  python E:\\llama.cpp\\convert_hf_to_gguf.py ...\\p1-zt-gguf-export ...
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MERGED = ROOT / "storage" / "hf-merged" / "p1-zt-merged"
EXPORT = ROOT / "storage" / "hf-merged" / "p1-zt-gguf-export"
LM_HEAD = "lm_head.weight"


def main() -> int:
    if not MERGED.is_dir():
        raise SystemExit(f"Missing {MERGED}")

    if EXPORT.exists():
        shutil.rmtree(EXPORT)
    shutil.copytree(MERGED, EXPORT)
    print(f"Copied merge → {EXPORT}", flush=True)

    config_path = EXPORT / "config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    config["tie_word_embeddings"] = True
    config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    print("Set tie_word_embeddings=true in export config.json", flush=True)

    from safetensors.torch import load_file, save_file

    shards = sorted(p for p in EXPORT.glob("*.safetensors"))
    if not shards:
        names = [p.name for p in sorted(EXPORT.iterdir())]
        raise SystemExit(f"No *.safetensors under {EXPORT}. Files: {names}")

    removed_any = False
    for shard_path in shards:
        tensors = dict(load_file(str(shard_path)))
        if LM_HEAD not in tensors:
            continue
        del tensors[LM_HEAD]
        save_file(tensors, str(shard_path))
        print(f"Removed {LM_HEAD} from {shard_path.name}", flush=True)
        removed_any = True

    index_path = EXPORT / "model.safetensors.index.json"
    if index_path.is_file():
        index = json.loads(index_path.read_text(encoding="utf-8"))
        weight_map: dict[str, str] = index.get("weight_map", {})
        if LM_HEAD in weight_map:
            weight_map.pop(LM_HEAD)
            index["weight_map"] = weight_map
            index_path.write_text(json.dumps(index, indent=2), encoding="utf-8")
            print("Updated model.safetensors.index.json", flush=True)

    if not removed_any:
        print(f"{LM_HEAD} not in export shards (already tied-only).", flush=True)
    print(f"Convert GGUF from: {EXPORT}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())