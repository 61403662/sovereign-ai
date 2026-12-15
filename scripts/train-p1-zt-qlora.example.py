#!/usr/bin/env python3
"""
P1-ZT probe · minimal QLoRA on 6-line jsonl (027 tier-2 example).

Requires separate venv (.venv-train): torch (CUDA), unsloth, transformers, trl.
Run with Ollama STOPPED. Target GPU: 8 GB class (RTX 2060) — 4-bit, small rank.

  cd E:\\sovereign-ai-repo
  .\\.venv-train\\Scripts\\activate
  python scripts/train-p1-zt-qlora.example.py

Output: storage/adapters/p1-zt/ (Ollama ADAPTER-compatible layout when export succeeds)
"""

from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSONL = ROOT / "data" / "finetune" / "p1_synthetic_rule.train.example.jsonl"
OUT = ROOT / "storage" / "adapters" / "p1-zt"

# Conservative for ~8 GB VRAM (Ollama off, desktop ideally idle)
MAX_SEQ_LENGTH = 512
LORA_R = 8
LORA_ALPHA = 16
NUM_EPOCHS = 3
LEARNING_RATE = 2e-4
MODEL_NAME = "unsloth/Qwen2.5-7B-Instruct-bnb-4bit"


def load_jsonl(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        rows.append(json.loads(line))
    if not rows:
        raise SystemExit(f"No training rows in {path}")
    return rows


def main() -> int:
    if not JSONL.is_file():
        raise SystemExit(f"Missing {JSONL}")

    try:
        import torch
        from datasets import Dataset
        from trl import SFTTrainer
        from transformers import TrainingArguments
        from unsloth import FastLanguageModel
    except ImportError as e:
        raise SystemExit(
            "Install train deps in .venv-train (see docs/journal/027-qlora-train-runbook.md): "
            f"{e}"
        ) from e

    if not torch.cuda.is_available():
        raise SystemExit("CUDA not available — need NVIDIA GPU with torch+cuda.")

    print(f"GPU: {torch.cuda.get_device_name(0)}", flush=True)
    print(f"VRAM total ~ {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB", flush=True)

    rows = load_jsonl(JSONL)
    print(f"Loaded {len(rows)} SFT rows from {JSONL.name}", flush=True)

    model, tokenizer = FastLanguageModel.from_pretrained(
        MODEL_NAME,
        max_seq_length=MAX_SEQ_LENGTH,
        load_in_4bit=True,
        dtype=None,
    )
    model = FastLanguageModel.get_peft_model(
        model,
        r=LORA_R,
        lora_alpha=LORA_ALPHA,
        lora_dropout=0.05,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        use_gradient_checkpointing="unsloth",
        random_state=3407,
    )

    def to_text(example: dict[str, str]) -> dict[str, str]:
        user = example["instruction"]
        assistant = example["output"]
        messages = [
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ]
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
        return {"text": text}

    ds = Dataset.from_list(rows).map(to_text)

    OUT.mkdir(parents=True, exist_ok=True)
    args = TrainingArguments(
        output_dir=str(OUT / "checkpoints"),
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        num_train_epochs=NUM_EPOCHS,
        learning_rate=LEARNING_RATE,
        logging_steps=1,
        save_strategy="no",
        report_to=[],
        optim="adamw_8bit",
        warmup_steps=2,
        lr_scheduler_type="linear",
        seed=3407,
    )

    import inspect

    sig = inspect.signature(SFTTrainer.__init__)
    st_kw: dict = {
        "model": model,
        "train_dataset": ds,
        "args": args,
        "dataset_text_field": "text",
        "max_seq_length": MAX_SEQ_LENGTH,
        "packing": False,
    }
    if "processing_class" in sig.parameters:
        st_kw["processing_class"] = tokenizer
    else:
        st_kw["tokenizer"] = tokenizer
    if "dataset_num_proc" in sig.parameters:
        st_kw["dataset_num_proc"] = 1
    trainer = SFTTrainer(**st_kw)
    trainer.train()

    # LoRA adapter for Ollama Modelfile ADAPTER .
    adapter_dir = OUT
    model.save_pretrained(str(adapter_dir))
    tokenizer.save_pretrained(str(adapter_dir))
    print(f"Wrote adapter to {adapter_dir}", flush=True)
    print("Next: Modelfile with FROM qwen2.5:7b-instruct-q4_K_M + ADAPTER . then ollama create", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())