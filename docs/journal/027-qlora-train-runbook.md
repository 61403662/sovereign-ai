# 027 · 本机 QLoRA 训练 runbook（P1 探针 ZT-）

供公众号 **027** 与 Deploy 实录使用。与 **`027-deploy-verification.md`**、`P1-weight-rule-probe.md` 一致；来源辨析见 **026** https://mp.weixin.qq.com/s/huRsUupL_PybeLsLYbJ2qg 。

**目标**：用 `data/finetune/p1_synthetic_rule.train.example.jsonl` 训一小包 adapter → Ollama **具名 tag** → 探针 **阶段 C** + **`deploy-verify-p1-baseline.cmd` 13/13**。

**非目标**：通用企业微调平台、云训练、把 BOM/SQL 数字训进权重。

---

## 0. 训前门禁

```powershell
cd E:\sovereign-ai-repo   # 或你的 Deploy 根
.\scripts\deploy-verify-p1-baseline.cmd
```

记下 `health` 的 **chat** / **embed** tag。

---

## 1. 语料

| 文件 | 用途 |
|------|------|
| `data/finetune/p1_synthetic_rule.train.example.jsonl` | **唯一** SFT 源（6 条，ZT- 规矩） |
| `data/samples/p1-synthetic-train-rule.md` | RAG 探针用 md；**训练不要求** md 在 raw（阶段 A 才拷 raw） |

复制语料到训练机（若分机训练）：只拷 **jsonl**，勿把生产 `data/raw` 整包上传云端。

---

## 2. 算力窗口

1. **停 Ollama**（Windows 服务或托盘退出），避免与 PyTorch 争 VRAM。  
2. `nvidia-smi` 确认空闲显存；7B QLoRA 小实验常见 **8 GB+**。  
3. 使用 **与基座一致** 的 HF 权重族（Qwen2.5-7B-Instruct），量化策略与日常 Ollama tag 不必字节级相同，但 **instruct 对齐** 可减少训坏风险。

---

## 3. 训练（本仓库不绑单一框架）

任选一条 **离线** 流水线，**输出**须为 Ollama Modelfile 可引用的 **adapter 目录**（常见：`adapter_config.json` + `adapter_model.safetensors` 或工具导出目录）。

### 3A. Windows 推荐（无 Unsloth · 不编译 xformers）

`pip install unsloth` 在 Windows 常会 **编译 xformers** 并因缺少 **Visual Studio C++** 失败（`C1083` / `subprocess-exited-with-error`）。P1 探针只需 6 条 SFT，用 **PEFT + bitsandbytes** 即可。

**先停 Ollama**，`nvidia-smi` 空闲宜 **>6 GB**。

```powershell
cd E:\sovereign-ai-repo
.\.venv-train\Scripts\Activate.ps1
.\.venv-train\Scripts\python.exe -m pip install --upgrade pip
.\.venv-train\Scripts\python.exe -m pip install torch==2.6.0 torchvision==0.21.0 --index-url https://download.pytorch.org/whl/cu124
.\.venv-train\Scripts\python.exe -m pip install bitsandbytes transformers datasets trl accelerate peft
.\.venv-train\Scripts\python.exe -c "import bitsandbytes as bnb; print('bnb ok', bnb.__version__)"
.\.venv-train\Scripts\python.exe scripts\train-p1-zt-qlora.peft.example.py
```

首次会从 Hugging Face 拉 **Qwen2.5-7B-Instruct**（体积大）。**国内直连 `huggingface.co` 常失败（10054/10060）**，同一 PowerShell 先设镜像再训：

```powershell
$env:HF_ENDPOINT = "https://hf-mirror.com"
.\.venv-train\Scripts\python.exe scripts\train-p1-zt-qlora.peft.example.py
```

或先离线下到本地（可断点续传），再训（脚本会自动用该目录）：

```powershell
$env:HF_ENDPOINT = "https://hf-mirror.com"
.\.venv-train\Scripts\python.exe -m pip install -U huggingface_hub
$env:HF_ENDPOINT = "https://hf-mirror.com"
.\.venv-train\Scripts\huggingface-cli.exe download Qwen/Qwen2.5-7B-Instruct --local-dir storage\hf\Qwen2.5-7B-Instruct --resume-download
# 若无 huggingface-cli.exe，试：.\.venv-train\Scripts\hf.exe download …
.\.venv-train\Scripts\python.exe scripts\train-p1-zt-qlora.peft.example.py
```

**C: 盘空间不足时**：模型已在 **`E:\...\storage\hf\Qwen2.5-7B-Instruct`** 时，先停训练，再设缓存也在 E:（勿让 HF 再往 `C:\Users\...\huggingface` 拷 15GB）：

```powershell
$env:SOVEREIGN_HF_HOME = "E:\sovereign-ai-repo\storage\hf-cache"
$env:SOVEREIGN_TRAIN_BASE_MODEL = "E:\sovereign-ai-repo\storage\hf\Qwen2.5-7B-Instruct"
git pull
.\.venv-train\Scripts\python.exe scripts\train-p1-zt-qlora.peft.example.py
```

可选释放 C:：`Remove-Item -Recurse -Force $env:USERPROFILE\.cache\huggingface\hub\* -ErrorAction SilentlyContinue`（仅删未下完的缓存）。

输出：**`storage\adapters\p1-zt`**。OOM → 关 Edge/微信，或脚本里 `NUM_EPOCHS=2`。

### 3B. Unsloth 脚本（Linux / 已装 VS C++ 的 Windows）

```powershell
python scripts\train-p1-zt-qlora.example.py
```

依赖：`pip install unsloth` 或 git 源（慢）。见 [Unsloth Windows 安装](https://docs.unsloth.ai/get-started/install/windows-installation)。

### 3C. 其他路径（自维护）

| 步骤 | 说明 |
|------|------|
| 环境 | 独立 venv：`torch`、模型依赖、`peft` / `transformers`；或 **Unsloth** / **Axolotl** 文档中的一键 QLoRA |
| 数据 | 将 jsonl 转为框架所需格式（Alpaca / ShareGPT）；字段：`instruction` → user，`output` → assistant |
| 超参 | 小 **rank**（如 8–16）、**1–3 epoch**、短 **max_seq**；探针语料易过拟合，以 **能答探针 + fan 不坏** 为准 |
| 导出 | 保存 **LoRA adapter**；必要时 merge 为 GGUF 的路径以你所用工具为准 |

### 3D. 记录（写入 `027-qlora-walkthrough-transcript.md`）

- GPU 型号、峰值 VRAM  
- 框架名与版本（如 Unsloth x.y）  
- 语料条数、epoch、最终 loss（可选）  
- adapter 输出目录路径  

---

## 4. 导入 Ollama（具名 tag）

先查版本：`ollama --version`

### 4A. Ollama **&lt; 0.34.1**（仍支持 `ADAPTER`）

在 **`storage\adapters\p1-zt`** 建 Modelfile：

```dockerfile
FROM qwen2.5:7b-instruct-q4_K_M
ADAPTER .
```

```powershell
ollama create qwen2.5:7b-instruct-q4_K_M-p1-zt -f Modelfile
```

### 4B. Ollama **≥ 0.34.1**（你看到的 `LoRA adapters are no longer supported`）

**`ADAPTER` 行已被拒绝**。P1 做法：**合并 LoRA → GGUF → `FROM` 单文件**（概念仍是「新 tag = 训后权重」，只是不再外挂 adapter 包）。

**1）合并 LoRA 到 HF 目录**（CPU、约 16GB+ 内存，E: 需 ~15GB 空闲）：

```powershell
cd E:\sovereign-ai-repo
$env:SOVEREIGN_TRAIN_BASE_MODEL = "E:\sovereign-ai-repo\storage\hf\Qwen2.5-7B-Instruct"
$env:USE_HUB_KERNELS = "false"
.\.venv-train\Scripts\python.exe scripts\merge-p1-zt-lora.example.py
```

**2）用 [llama.cpp](https://github.com/ggerganov/llama.cpp) 转 GGUF 并量化**（Windows 可用 Release 里的 `llama-quantize.exe`，或 WSL）：

```powershell
# 示例：在 llama.cpp 目录
.\.venv-train\Scripts\python.exe scripts\fix-merged-qwen-for-gguf.example.py
# 只转 export 副本（勿再对 p1-zt-merged 跑 fix，以免删掉 lm_head 后 HF 自检乱码）
python convert_hf_to_gguf.py E:\sovereign-ai-repo\storage\hf-merged\p1-zt-gguf-export --outfile E:\sovereign-ai-repo\storage\gguf\p1-zt-f16.gguf --outtype f16
.\llama-quantize.exe E:\sovereign-ai-repo\storage\gguf\p1-zt-f16.gguf E:\sovereign-ai-repo\storage\gguf\p1-zt-q4_K_M.gguf Q4_K_M
```

**3）转 GGUF 前修 Qwen tie（避免 `duplicate output.weight`）**：

```powershell
.\.venv-train\Scripts\python.exe scripts\fix-merged-qwen-for-gguf.example.py
# 期望：Removed lm_head.weight from model.safetensors
```

**4）Ollama：一份权重 + 基座聊天模板（不要用 `ollama show` 里那行 blob `FROM`）**

- **只有** `FROM ./p1-zt-q4_K_M.gguf` → 能 `run`，但没有 `TEMPLATE` 会乱码刷屏。
- **`ollama show` 整段复制且保留** `FROM E:\ollama\models\blobs\sha256-2bada8...` **或文件里有两个 `FROM`** → manifest **叠两套 7B 权重**，`run` 报 `duplicate tensor "output_norm.weight"`。

用脚本生成（推荐）：

```powershell
cd E:\sovereign-ai-repo\storage\gguf
..\..\scripts\build-ollama-modelfile-p1zt.example.ps1
Select-String -Pattern '^\s*FROM\s' Modelfile-p1zt.txt   # 必须只有 1 行

ollama rm qwen2.5:7b-instruct-q4_K_M-p1-zt
ollama create qwen2.5:7b-instruct-q4_K_M-p1-zt -f Modelfile-p1zt.txt
```

**`ollama create` 合格日志**：只有你的 GGUF 层（例如 `sha256-5847d07b...`），**不得**再出现官方基座权重 `sha256-2bada8...`。

```powershell
ollama run qwen2.5:7b-instruct-q4_K_M-p1-zt "P1 探针里批号前缀是什么？"
# 期望：必须使用 ZT- 前缀。（与 PEFT 自测一致）
```

可选：检查 GGUF 自身无重名 tensor：

```powershell
.\.venv-train\Scripts\python.exe scripts\inspect-gguf-tensor-names.example.py
```

**训后 merge 自检（在怪 Ollama 之前）**：

```powershell
ollama ps   # 若有占 GPU 的模型，先 stop，避免 fp16 7B 装不全 → meta device 乱码
$env:USE_HUB_KERNELS = "false"
.\.venv-train\Scripts\python.exe scripts\verify-merged-p1-zt-probe.example.py
# 仍乱码或 meta：$env:SOVEREIGN_VERIFY_DEVICE = "cpu" 再跑（慢但装全权重）
```

若 **adapter 自测 PASS、merge 自检 FAIL**（乱码）→ 多半是 **`fix-merged` 曾在 `p1-zt-merged` 上删过 `lm_head`**。顺序应为：

```powershell
.\.venv-train\Scripts\python.exe scripts\verify-peft-p1-zt-probe.example.py   # adapter 仍 OK？
.\.venv-train\Scripts\python.exe scripts\merge-p1-zt-lora.example.py         # 覆盖 p1-zt-merged
$env:SOVEREIGN_VERIFY_DEVICE = "cpu"
.\.venv-train\Scripts\python.exe scripts\verify-merged-p1-zt-probe.example.py  # 必须先 PASS
.\.venv-train\Scripts\python.exe scripts\fix-merged-qwen-for-gguf.example.py   # 只写 p1-zt-gguf-export
# 再 convert / quantize / ollama create
```

**若 GGUF + 完整 TEMPLATE 仍乱码（HF merge 自检已 PASS）**：

1. 先 **minimal GGUF**（只用 GGUF 内嵌 chat 元数据 + stop）：`scripts/ollama-create-p1zt-minimal-gguf.example.ps1`
2. 仍不行则 **Ollama 直接吃 HF 目录**（跳过手转 GGUF）：`scripts/ollama-create-p1zt-from-hf.example.ps1` → tag `qwen2.5:7b-instruct-p1-zt`，`models.yaml` 可指向该 tag。

Ollama 探针须用 `scripts/p1-probe-question.txt`（勿在 PS5 手打中文，易 mojibake）。

**禁止** `ollama create` 覆盖生产 tag。新 tag 仅用于 P1 验证。

---

## 5. 切换问答配置

1. 编辑 **`config/models.yaml`**（路径以仓库为准）：`chat` → **`qwen2.5:7b-instruct-q4_K_M-p1-zt`**（示例）。  
2. `.\scripts\health.cmd` 确认生效。  
3. 确保 **raw 中无** `p1-synthetic-train-rule.md`，且已 **`ingest --prune`**（与 025 EX5B 一致）。

---

## 6. 探针 C + 训后门禁

```powershell
.\scripts\p1-weight-rule-probe.ps1 -Phase after-base      # 可选复核：基座无 ZT-
# 确认 models.yaml 已指向 adapter tag
.\scripts\p1-weight-rule-probe.ps1 -Phase after-adapter
.\scripts\deploy-verify-p1-baseline.cmd
```

**通过标准**

- `after-adapter` eval：**含 ZT-**，**无**探针 md 引用，`expected_must_not_contain` 等见 `eval/p1_weight_rule_probe.*.jsonl`。  
- **门禁 0**：**13/13**，价钱题仍为 **26.7 / 26.8**。

验毕可将 `models.yaml` **chat** 改回基座 tag。

---

## 7. 与 025 walkthrough 的关系

| 步骤 | 025 walkthrough | 027 |
|------|-----------------|-----|
| EX5A/B | 自动（with-doc → prune → base） | 假定已完成或手动同序 |
| 训练 | **跳过** | **本篇核心** |
| EX5C | **跳过** | `after-adapter` + baseline |

可选：在 `027` 实录后向 `025-deploy-walkthrough-transcript.md` 补 **例 5C** 一行。

---

## 8. 故障

见 **027** 正文第六节；**fan 失败 = adapter 作废**。

---

## 9. 发文检查（编辑）

- [ ] `027-qlora-walkthrough-transcript.md` 已填  
- [ ] 正文「Deploy 实录」非占位  
- [ ] `SERIES-ARTICLE-MAP.md` 027 标 **已发布** + 链接  
- [ ] 封面 `wechat-ready-027/`（脚本待加时可手制）