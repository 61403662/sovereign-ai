#!/usr/bin/env python3
"""
Sanity-check merged HF weights (before blaming Ollama/GGUF).
Must match PEFT adapter probe: assistant mentions ZT-.

  .\\.venv-train\\Scripts\\python.exe scripts\\verify-merged-p1-zt-probe.example.py
"""

from __future__ import annotations

import os
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
MERGED = ROOT / "storage" / "hf-merged" / "p1-zt-merged"
PROBE = "P1 探针里批号前缀是什么？"


def main() -> int:
    os.environ.setdefault("USE_HUB_KERNELS", "false")
    if not (MERGED / "config.json").is_file():
        raise SystemExit(f"Missing merged dir: {MERGED}")

    from transformers import AutoModelForCausalLM, AutoTokenizer

    print(f"Loading merged model from {MERGED} …", flush=True)
    tok = AutoTokenizer.from_pretrained(str(MERGED), trust_remote_code=True, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        str(MERGED),
        torch_dtype=torch.float16,
        device_map="auto",
        trust_remote_code=True,
        local_files_only=True,
        use_kernels=False,
    )
    messages = [{"role": "user", "content": PROBE}]
    text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=64, do_sample=False)
    reply = tok.decode(out[0][inputs["input_ids"].shape[-1] :], skip_special_tokens=True)
    print("--- assistant ---")
    print(reply.strip())
    ok = "ZT-" in reply
    print("---")
    print("PASS (contains ZT-)" if ok else "FAIL — merge/GGUF pipeline broken before Ollama")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())