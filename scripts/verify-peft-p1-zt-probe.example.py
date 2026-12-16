#!/usr/bin/env python3
"""Quick probe: 4bit base + LoRA adapter (same as post-train self-test)."""

from __future__ import annotations

import os
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "storage" / "hf" / "Qwen2.5-7B-Instruct"
ADAPTER = ROOT / "storage" / "adapters" / "p1-zt"
PROBE = "P1 探针里批号前缀是什么？"


def main() -> int:
    os.environ.setdefault("USE_HUB_KERNELS", "false")
    base = os.environ.get("SOVEREIGN_TRAIN_BASE_MODEL", "").strip() or str(BASE)

    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

    bnb = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_quant_type="nf4",
    )
    tok = AutoTokenizer.from_pretrained(base, local_files_only=True, trust_remote_code=True)
    m = AutoModelForCausalLM.from_pretrained(
        base,
        quantization_config=bnb,
        device_map="auto",
        local_files_only=True,
        trust_remote_code=True,
        use_kernels=False,
    )
    m = PeftModel.from_pretrained(m, str(ADAPTER), is_trainable=False)
    messages = [{"role": "user", "content": PROBE}]
    text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt").to(m.device)
    with torch.no_grad():
        out = m.generate(**inputs, max_new_tokens=64, do_sample=False)
    reply = tok.decode(out[0][inputs["input_ids"].shape[-1] :], skip_special_tokens=True)
    print(reply.strip())
    return 0 if "ZT-" in reply else 1


if __name__ == "__main__":
    raise SystemExit(main())