# §5.2 Deploy · 公众号正文片段

---

### Deploy：git pull 与脚本

**问题 7：443 能通，git pull 却 21 秒超时**

先隔 1～2 分钟 **再 pull 一次**（我经常第二下就过）。仍失败：

```
cd E:\sovereign-ai-repo
.\scripts\deploy-git-doctor.cmd
.\scripts\deploy-git-doctor.cmd -ApplyFixes
```

还不稳：把 `origin` 改成 GitHub **SSH**（仓库 `docs/runbook.md` 有步骤）；或 WSL 里 `git pull` 后用 rsync 同步到 `E:\sovereign-ai-repo`（不覆盖 `data\raw` 和 `storage`）。

**问题 8：运行 deploy-git-doctor.ps1 提示「禁止运行脚本」**

不要改整机策略，用：

```
.\scripts\deploy-git-doctor.cmd
```

或：

```
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\deploy-git-doctor.ps1
```

pull 成功后才能用到最新 ask 逻辑；**语料和索引在 pull 时不会被覆盖。**
