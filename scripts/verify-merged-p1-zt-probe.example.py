#!/usr/bin/env python3
"""
Sanity-check merged HF weights (before blaming Ollama/GGUF).
Must match PEFT adapter probe: assistant mentions ZT-.

Do NOT use device_map=auto here — on 8GB VRAM with Ollama running it leaves
layers on the meta device and generation becomes garbage.

  # Free VRAM first (stop Ollama), then:
  .\\.venv-train\\Scripts\\python.exe scripts\\verify-merged-p1-zt-probe.example.py

  # Or force CPU (slow but ~14GB RAM, always loads full weights):
  $env:SOVEREIGN_VERIFY_DEVICE = "cpu"
  .\\.venv-train\\Scripts\\python.exe scripts\\verify-merged-p1-zt-probe.example.py
"""

from __future__ import annotations

import os
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
MERGED = ROOT / "storage" / "hf-merged" / "p1-zt-merged"
PROBE = "P1 探针里批号前缀是什么？"


def _pick_device() -> str:
    override = os.environ.get("SOVEREIGN_VERIFY_DEVICE", "").strip().lower()
    if override in ("cpu", "cuda", "cuda:0"):
        return override
    if torch.cuda.is_available():
        return "cuda:0"
    return "cpu"


def _assert_no_meta(model: torch.nn.Module) -> None:
    bad = [n for n, p in model.named_parameters() if p.device.type == "meta"]
    if bad:
        names = ", ".join(bad[:8])
        more = f" (+{len(bad) - 8} more)" if len(bad) > 8 else ""
        raise SystemExit(
            f"Model has {len(bad)} parameter(s) on meta device ({names}{more}). "
            "Stop Ollama to free VRAM, or set SOVEREIGN_VERIFY_DEVICE=cpu and retry."
        )


def main() -> int:
    os.environ.setdefault("USE_HUB_KERNELS", "false")
    if not (MERGED / "config.json").is_file():
        raise SystemExit(f"Missing merged dir: {MERGED}")

    device = _pick_device()
    print(f"Device: {device} (set SOVEREIGN_VERIFY_DEVICE=cpu to force CPU)", flush=True)
    if device.startswith("cuda"):
        print("Tip: run `ollama stop <model>` / close Ollama — full fp16 7B needs ~14GB VRAM.", flush=True)

    from transformers import AutoModelForCausalLM, AutoTokenizer

    print(f"Loading merged model from {MERGED} …", flush=True)
    tok = AutoTokenizer.from_pretrained(str(MERGED), trust_remote_code=True, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        str(MERGED),
        torch_dtype=torch.float16,
        device_map={"": device},
        low_cpu_mem_usage=False,
        trust_remote_code=True,
        local_files_only=True,
        use_kernels=False,
    )
    if getattr(model.config, "tie_word_embeddings", False):
        model.tie_weights()
    _assert_no_meta(model)
    run_device = next(model.parameters()).device

    messages = [{"role": "user", "content": PROBE}]
    text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt").to(run_device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=64, do_sample=False)
    reply = tok.decode(out[0][inputs["input_ids"].shape[-1] :], skip_special_tokens=True)
    print("--- assistant ---")
    print(reply.strip())
    ok = "ZT-" in reply
    print("---")
    if ok:
        print("PASS (contains ZT-) — merge OK; fix Ollama Modelfile / GGUF if needed.")
    else:
        print(
            "FAIL — if PEFT adapter self-test still passes, re-run merge-p1-zt-lora.example.py "
            "then this script again (CPU mode)."
        )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())