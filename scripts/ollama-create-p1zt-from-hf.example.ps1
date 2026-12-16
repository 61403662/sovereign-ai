# NOT SUPPORTED on Windows Ollama 0.40.x for Qwen2 HF folders (MLX importer error).
# Use: .\scripts\ollama-create-p1zt-from-gguf.example.ps1

Write-Host @"

STOP: Ollama on this machine cannot import HF safetensors for Qwen2:
  Error example: unsupported MLX architecture: model "Qwen2ForCausalLM"

Use the GGUF pipeline instead (merge verify PASS -> fix export -> convert -> this repo script):

  .\scripts\ollama-create-p1zt-from-gguf.example.ps1

See docs/journal/027-qlora-train-runbook.md section 4B.

"@ -ForegroundColor Yellow
exit 2