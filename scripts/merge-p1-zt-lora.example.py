#!/usr/bin/env python3
"""
Merge P1-ZT LoRA into base HF weights (for Ollama >= 0.34.1, which rejects Modelfile ADAPTER).

Reads:
  storage/hf/Qwen2.5-7B-Instruct  (or SOVEREIGN_TRAIN_BASE_MODEL)
  storage/adapters/p1-zt

Writes:
  storage/hf-merged/p1-zt-merged  (full weights, ~15GB on disk)

Then convert to GGUF with llama.cpp (see 027-qlora-train-runbook.md §4B).

  .\\.venv-train\\Scripts\\python.exe scripts\\merge-p1-zt-lora.example.py

Needs roughly 16GB+ system RAM (loads on CPU in float16). Close other apps.
"""

from __future__ import annotations

import os
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "storage" / "adapters" / "p1-zt"
HF_LOCAL = ROOT / "storage" / "hf" / "Qwen2.5-7B-Instruct"
OUT = ROOT / "storage" / "hf-merged" / "p1-zt-merged"


def resolve_base() -> str:
    override = os.environ.get("SOVEREIGN_TRAIN_BASE_MODEL", "").strip()
    if override:
        return override
    if HF_LOCAL.is_dir() and (HF_LOCAL / "config.json").is_file():
        return str(HF_LOCAL)
    raise SystemExit("Set SOVEREIGN_TRAIN_BASE_MODEL or download base to storage/hf/Qwen2.5-7B-Instruct")


def main() -> int:
    os.environ.setdefault("USE_HUB_KERNELS", "false")
    if not (ADAPTER / "adapter_config.json").is_file():
        raise SystemExit(f"Missing LoRA adapter under {ADAPTER}")

    base = resolve_base()
    print(f"Base: {base}", flush=True)
    print(f"Adapter: {ADAPTER}", flush=True)
    print("Loading base on CPU (float16) — may take several minutes …", flush=True)

    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tok_kw = {"trust_remote_code": True, "local_files_only": True}
    tokenizer = AutoTokenizer.from_pretrained(base, **tok_kw)

    model = AutoModelForCausalLM.from_pretrained(
        base,
        torch_dtype=torch.float16,
        device_map={"": "cpu"},
        low_cpu_mem_usage=True,
        trust_remote_code=True,
        local_files_only=True,
        use_kernels=False,
    )
    print("Attaching adapter and merging …", flush=True)
    model = PeftModel.from_pretrained(model, str(ADAPTER), is_trainable=False)
    model = model.merge_and_unload()

    OUT.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(OUT), safe_serialization=True)
    tokenizer.save_pretrained(str(OUT))
    print(f"Wrote merged model to {OUT}", flush=True)
    print("Next: llama.cpp convert_hf_to_gguf + quantize Q4_K_M → ollama create FROM gguf", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())