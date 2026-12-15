#!/usr/bin/env python3
"""
P1-ZT probe · QLoRA without Unsloth (Windows-friendly: no xformers compile).

Deps: torch+cuda, transformers, peft, bitsandbytes, datasets, trl, accelerate.
Ollama STOPPED. ~8 GB VRAM (4-bit Qwen2.5-7B-Instruct + small LoRA).

  .\\.venv-train\\Scripts\\python.exe scripts\\train-p1-zt-qlora.peft.example.py

Output: storage/adapters/p1-zt/
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
JSONL = ROOT / "data" / "finetune" / "p1_synthetic_rule.train.example.jsonl"
OUT = ROOT / "storage" / "adapters" / "p1-zt"
HF_LOCAL = ROOT / "storage" / "hf" / "Qwen2.5-7B-Instruct"

MAX_SEQ_LENGTH = 512
LORA_R = 8
LORA_ALPHA = 16
NUM_EPOCHS = 3
LEARNING_RATE = 2e-4
HF_REPO = "Qwen/Qwen2.5-7B-Instruct"


def resolve_model_id() -> str:
    override = os.environ.get("SOVEREIGN_TRAIN_BASE_MODEL", "").strip()
    if override:
        return override
    if HF_LOCAL.is_dir() and (HF_LOCAL / "config.json").is_file():
        return str(HF_LOCAL)
    return HF_REPO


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

    if not torch.cuda.is_available():
        raise SystemExit("CUDA not available — install torch with cu124/cu126 first.")

    from datasets import Dataset
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        BitsAndBytesConfig,
        TrainingArguments,
    )
    from trl import SFTTrainer

    print(f"GPU: {torch.cuda.get_device_name(0)}", flush=True)
    print(f"VRAM total ~ {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB", flush=True)

    rows = load_jsonl(JSONL)
    print(f"Loaded {len(rows)} SFT rows from {JSONL.name}", flush=True)

    model_id = resolve_model_id()
    if model_id == HF_REPO and not os.environ.get("HF_ENDPOINT"):
        print(
            "Tip: if huggingface.co times out, set HF_ENDPOINT=https://hf-mirror.com "
            "or download to storage/hf/Qwen2.5-7B-Instruct (see 027-qlora-train-runbook.md).",
            flush=True,
        )
    print(f"Base model: {model_id}", flush=True)

    compute_dtype = torch.float16
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=compute_dtype,
        bnb_4bit_use_double_quant=True,
    )

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        quantization_config=bnb_config,
        device_map="auto",
        torch_dtype=compute_dtype,
        trust_remote_code=True,
    )
    model.config.use_cache = False
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)

    peft_config = LoraConfig(
        r=LORA_R,
        lora_alpha=LORA_ALPHA,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, peft_config)
    model.print_trainable_parameters()

    def to_text(example: dict[str, str]) -> dict[str, str]:
        messages = [
            {"role": "user", "content": example["instruction"]},
            {"role": "assistant", "content": example["output"]},
        ]
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
        return {"text": text}

    ds = Dataset.from_list(rows).map(to_text)

    OUT.mkdir(parents=True, exist_ok=True)
    train_kw = dict(
        output_dir=str(OUT / "checkpoints"),
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        num_train_epochs=NUM_EPOCHS,
        learning_rate=LEARNING_RATE,
        logging_steps=1,
        save_strategy="no",
        report_to=[],
        optim="adamw_torch",
        warmup_steps=2,
        lr_scheduler_type="linear",
        seed=3407,
        fp16=True,
        gradient_checkpointing=True,
    )

    def _make_trainer() -> SFTTrainer:
        import inspect

        sig = inspect.signature(SFTTrainer.__init__)
        try:
            from trl import SFTConfig

            args = SFTConfig(
                **train_kw,
                max_seq_length=MAX_SEQ_LENGTH,
                dataset_text_field="text",
                packing=False,
                dataset_num_proc=1,
            )
        except (ImportError, TypeError):
            args = TrainingArguments(**train_kw)

        kwargs: dict = {"model": model, "train_dataset": ds, "args": args}
        if "processing_class" in sig.parameters:
            kwargs["processing_class"] = tokenizer
        elif "tokenizer" in sig.parameters:
            kwargs["tokenizer"] = tokenizer
        if not hasattr(args, "max_seq_length"):
            if "dataset_text_field" in sig.parameters:
                kwargs["dataset_text_field"] = "text"
            if "max_seq_length" in sig.parameters:
                kwargs["max_seq_length"] = MAX_SEQ_LENGTH
            if "packing" in sig.parameters:
                kwargs["packing"] = False
            if "dataset_num_proc" in sig.parameters:
                kwargs["dataset_num_proc"] = 1
        return SFTTrainer(**kwargs)

    trainer = _make_trainer()
    trainer.train()

    model.save_pretrained(str(OUT))
    tokenizer.save_pretrained(str(OUT))
    print(f"Wrote adapter to {OUT}", flush=True)
    print("Next: Modelfile FROM qwen2.5:7b-instruct-q4_K_M + ADAPTER . → ollama create", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())