# §五 问答检索 · 公众号正文片段（复制到 mp 后台，勿当 Markdown 发）

配图：图5 `sovereign-ai-04-fig5-troubleshoot.jpg`（可选）；每条下面有具体命令。

---

## 五、换正式语料当天遇到的问题（现象 → 具体怎么处理）

下面按「先 pull 代码、再动语料、最后 ask」来写。代码在 GitHub，语料只在 `E:\sovereign-ai-repo\data\raw`，pull **不会**删掉你的 plan。

**建议当天验收顺序（照着做一遍）**

1. `cd E:\sovereign-ai-repo` → `git pull`（拉不下来见本文「Deploy：git pull」小节）
2. 若改过 `raw` 里的 md（增删、换了一批 plan）→ `ingest --reset`
3. 用下面四类题各问一次，都过了再截图发公众号

---

### 问题 1：问「目标与原则一节」，答「未包含」，引用却是 #子计划导航

**人话原因：** 长 plan 里「子计划导航」太长、和目标小节在向量上太像；旧版检索没把「目标与原则」问法当回事，上下文前排全是导航表。

**具体处理：**

```
cd E:\sovereign-ai-repo
git pull
.\.venv\Scripts\python.exe -m sovereign_ai.ask "某总 plan 目标与原则一节说了什么？"
```

仍不对则检查：

1. 打开 `data\raw`，确认总 plan 的 md 在里面，文内真有「## 目标与原则」
2. 再执行一次全量重建索引：

```
.\.venv\Scripts\python.exe -m sovereign_ai.ingest --reset
```

3. 用**同一句话**再问。期望：答案有 FAN/POD/PSI、ORG 等要点，引用行含 `#目标与原则`，不要只剩 `#子计划导航`。

---

### 问题 2：问「两个 plan 分别管什么」，只讲清一个，另一个被说成「子计划」

**人话原因：** 「分别管」被误当成「讲总目标」，检索上下文几乎全是总 plan；另一个 plan 的 **Scope** 排在后面，7B 就猜。

**具体处理：**

```
git pull
dir E:\sovereign-ai-repo\data\raw\*.md
```

确认 **两个** plan 的 md 都在（一个偏 pipeline 展开、一个是总 plan + 子 plan）。

```
.\.venv\Scripts\python.exe -m sovereign_ai.ask "Plan-A 和 Plan-B 分别管什么？"
```

（发表稿用 Plan-A/B；自测可用你真实工单号。）

期望：A 讲 Scope（页面 `+` 展开、FI/FFB/SI 边界等），B 讲总体入口 / 子计划分工；引用里分别出现 **两个不同 md 文件** 的章节（如 `#Scope` 与 `#Plan 管理约束` 或 `#目标与原则`）。只 pull、不 reset 也可以试；若 raw 刚换过，务必先 `ingest --reset`。

---

### 问题 3：答案对了，引用来源只有 1 个文件

**人话原因：** 以前脚注只跟「排名第一」的那份 plan；双 plan 对比需要 **每个 plan 各引一节**。

**具体处理：**

```
git pull
.\.venv\Scripts\python.exe -m sovereign_ai.ask "Plan-A 和 Plan-B 分别管什么？"
```

看输出末尾「引用来源」是否 **两行、两个路径**。若仍只有一行，说明代码还没拉到最新，重复 `git pull` 或换 SSH pull（见 runbook），不要改 `raw`。

---

### 问题 4：答案对了，脚注章节和肉眼段落不完全一致

**人话原因：** 模型读了好几段检索结果，脚注只列 1～2 段（Phase 1 设计如此）。

**具体处理：** 不用调代码。以 **答案 + 在本机 md 里搜索章节名** 为准；细则问题可再把问法写具体一点重问。

---

### 问题 5：换过 raw，仍 cite 已删的样例 md

**人话原因：** 没带 reset，Chroma 里留着旧 chunk。

**具体处理：**

```
.\.venv\Scripts\python.exe -m sovereign_ai.ingest --reset
```

再 ask。引用里不应再出现已删除的样例文件名。

---

### 问题 6：PowerShell 里问题很长、引号报错

**人话原因：** 和模型无关，是 shell 引号嵌套。

**具体处理：**

```powershell
cd E:\sovereign-ai-repo
$q = @'
Plan-A 和 Plan-B 分别管什么？请按 Scope 和总 plan 入口概括。
'@
.\.venv\Scripts\python.exe -m sovereign_ai.ask $q
```

---

（接 Deploy 小节：git pull 超时、禁止运行 .ps1 → 用 `deploy-git-doctor.cmd` 等，见母稿 §5.2 或图5。）
