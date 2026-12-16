#!/usr/bin/env python3
"""
Qwen2.x merged checkpoints often save lm_head.weight duplicate of embed_tokens.
convert_hf_to_gguf then emits duplicate output.weight; Ollama 0.40 rejects the GGUF.

Does NOT mutate storage/hf-merged/p1-zt-merged.
Writes GGUF-export copy (no full directory duplicate via copytree — saves disk):

  storage/hf-merged/p1-zt-gguf-export

Needs ~one extra model.safetensors worth of free space on the drive (not 2× full tree).

  python scripts/fix-merged-qwen-for-gguf.example.py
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
    EXPORT.mkdir(parents=True)

    from safetensors.torch import load_file, save_file

    shards = sorted(p for p in MERGED.glob("*.safetensors"))
    if not shards:
        names = [p.name for p in sorted(MERGED.iterdir())]
        raise SystemExit(f"No *.safetensors under {MERGED}. Files: {names}")

    removed_any = False
    for shard_path in shards:
        out_shard = EXPORT / shard_path.name
        tensors = dict(load_file(str(shard_path)))
        if LM_HEAD in tensors:
            del tensors[LM_HEAD]
            removed_any = True
        save_file(tensors, str(out_shard))
        print(f"Wrote {out_shard.name}" + (f" (dropped {LM_HEAD})" if LM_HEAD not in tensors and removed_any else ""), flush=True)

    for item in MERGED.iterdir():
        if item.is_dir():
            shutil.copytree(item, EXPORT / item.name)
        elif item.suffix != ".safetensors":
            shutil.copy2(item, EXPORT / item.name)

    config_path = EXPORT / "config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    config["tie_word_embeddings"] = True
    config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    print("Set tie_word_embeddings=true in export config.json", flush=True)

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
        print(f"{LM_HEAD} not found in source shards.", flush=True)
    print(f"GGUF convert input: {EXPORT}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())