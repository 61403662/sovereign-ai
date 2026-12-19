# 公众号上传图片（Deploy / IDE 浏览器）

## 顶栏「有 N 个内容陷入失败」

表示后台有一篇图文/素材 **同步或上传卡在失败态**，继续在同一条草稿里点「本地上传」常会 **一点文件就失败**。

**建议顺序（约 3 分钟）：**

1. 点 **「查看失败内容」** → 记住标题 → **删除该条失败图文**（或从失败列表里移除）。
2. 左侧 **内容与互动 → 素材库 → 图片**：删掉带红叉 / 上传失败的条目。
3. **不要**再打开旧草稿 → **首页 → 新的创作 → 图文 → 写新图文**，正文重新粘贴 `017-wechat-body.txt`。
4. 先传封面（见下），再插图。

清掉失败态后，多数「选文件即失败」会消失；若仍失败，再往下排查。

## 账号未完成资料（IDE 编辑器里可见时优先）

若侧栏或账号区同时出现：

- **公众号尚未实名**
- **未设置头像和名称**
- **未认证**

请先 **设置与开发 → 公众号设置** 补 **头像、名称**，并完成 **实名认证**（按后台引导）。未实名账号上 **选任意本地图片均可能秒失败**，与文件体积无关（Cursor IDE 浏览器里复现：封面区「上传失败」+ 校验「图片不能为空」）。

完成后再 **新建图文** 传封面；不要继续用已失败多轮的同一条草稿。

## 封面「上传失败」最常见原因

1. **IDE 内嵌浏览器**：与系统 Chrome 行为可能一致；若未实名则同样秒失败。Automation **不能代点系统文件对话框**（仅能你本机选 `E:\...`）。
2. **先传封面、再插图**：必须先解决正文上方 **图文封面**（灰框 +「上传失败」），再正文里「图片 → 本地上传」。
3. **本机路径**：只从 **`E:\sovereign-ai-repo\assets\wechat-ready-17\`** 选，勿用 WSL 路径。
4. **封面体积**（次要）：仅当「大图失败、小图成功」时再考虑；**探针也失败则与大小无关**。
5. **探针**：先传 **`upload-test-tiny.jpg`（约 775 字节）** 做封面。探针失败 → 按下面「非体积原因」排查。
6. **扫码备选**：封面区或工具栏 **图片 → 微信扫码上传**，手机相册传同一张 jpg（可先 AirDrop/微信发图到手机）。
7. **未实名**：侧栏「公众号尚未实名」时，部分账号上传不稳定，先完成实名或仅用扫码上传。

## 非体积原因（选文件立刻失败时优先）

**已确认：任何 jpg（含 <1KB 探针）均立即失败 → 与大小、比例无关。** 按下面从「能否绕过文件选择器」到「账号/网络」排查。

| 现象 | 优先处理 |
|------|----------|
| 顶栏「有 N 个内容陷入失败」 | 查看并 **删除失败图文/素材**，**新建**图文，勿续编旧稿 |
| 只在 Cursor / Simple Browser 里失败 | **系统 Chrome 或 Edge** 单独开 `mp.weixin.qq.com` |
| 从 `\\wsl$\...` 或 Linux 路径选文件 | 只从 **`E:\...`** 选；图先用 `git pull` 拉到 Deploy |
| **本地上传全挂**（素材库、封面、正文均如此） | 见下节 **「全站本地上传失效」** |
| 登录态异常 | 退出公众平台 → 重新扫码登录；清该站点 cookie 后重登 |
| 扩展干扰 | 无痕窗口试一次（关广告/隐私类扩展） |

## 全站本地上传失效（立即失败、与文件无关）

按 **A → F** 做，每步只判断「能不能上图」，不必改图。

| 步骤 | 操作 | 结论 |
|------|------|------|
| **A** | **内容与互动 → 素材库 → 图片 → 本地上传**（不进图文编辑器） | 这里也秒失败 → 不是某篇草稿坏了，是账号/浏览器/网络 |
| **B** | **复制粘贴**：Windows 用「照片」打开 `cover.jpg` → 全选复制 → 光标在正文里 **Ctrl+V** | 能出图 → 官方社区常见：**文件选择器通道坏了**，发文可暂时全靠粘贴 + 扫码 |
| **C** | 编辑器里 **图片 → 扫码上传**（手机传 1 张） | 能 → 封面/插图都用扫码完成本期 |
| **D** | 手机 **「订阅号助手」App** 新建/编辑图文上传封面与插图 | PC 全挂时用手机端发 |
| **E** | F12 → **Network**，再点一次本地上传，找变红的请求（常含 `upload`、`filetransfer`、`mmbiz`） | 记下 **HTTP 状态码** 与响应里 **errcode/errmsg**（可截图发维护者） |
| **F** | 换网络：**手机热点**；关公司 VPN/代理；关 HTTPS 扫描类杀软 | **热点仍秒失败** → 基本排除公司网；见下「选文件即失败」 |
| **G** | F12 → **Console**：选图瞬间是否有红色报错 | 无 Network 请求、仅有 Console 错 → 本机浏览器/扩展/杀软拦截前端逻辑 |

### 选文件即失败（热点亦然）

判定：**一在文件对话框点「打开」就立刻红字/上传失败**，且换网无效 → 问题在 **PC 文件选择 → 编辑器** 这条链，不是图片内容。

**本期发文（按顺序试，直到有一张图能进编辑器）：**

1. **不经过选文件**：`cover.jpg` 用「照片」打开 → 复制 → 正文 **Ctrl+V**；封面区有时可粘贴，不行则下一步。  
2. **扫码上传**：手机先微信收图，编辑器 **图片 → 扫码上传**。  
3. **订阅号助手（手机）**：整篇在手机端建稿、封面、插图；PC 只负责粘正文文字亦可。  
4. **换浏览器**：Firefox 或 Edge **另一个配置文件** / 全新 Windows 用户（排除扩展与策略）。  
5. **F12 → Network**：选图时若 **没有任何上传请求** → 截图 Console，公众平台 **帮助与反馈** 描述「热点下素材库本地上传选图即失败」。

PC 端修好前，**不必再压图或换路径**。

## F12：Console vs Network

| 现象 | 含义 |
|------|------|
| Console 只有 `Permissions policy violation: unload is not allowed`（`mp-common-utils` / `jsmonitor_report`） | **可忽略**，埋点脚本在受限环境里不能注册 `unload`，**不等于上传接口失败** |
| 选图瞬间 Network **没有任何** `upload` / `filetransfer` / `mmbiz` 请求 | **上传请求未发出** → 账号/草稿失败态/前端校验秒拒，或需在 Network 勾选 **保留日志** 后重试 |
| 有红色请求 | 看 **Status** + Response 里 `errcode`/`errmsg`，截图（打码 `token`）用于反馈客服 |

**抓包步骤**：F12 → Network → 勾选「保留日志」→ 清列表 → 再选一次最小 jpg → 立刻看是否出现新条目；同时 Console 过滤器输入 `-Violation` 只看 Error。

微信开放社区曾有用户反馈：**所有方式本地上传失败，仅复制粘贴可用**（官方后续曾恢复）。本期优先 **B + C** 把 AI-17 发出去，再慢慢查 E/F。

## 一键生成 wechat-ready 图（Deploy）

```bat
cd /d E:\sovereign-ai-repo
git pull
scripts\prepare-wechat-images.cmd 17
```

输出目录：`assets\wechat-ready-17\`

## AI-17 文件列表（推荐）

| 用途 | 文件 |
|------|------|
| 封面（推荐） | `wechat-ready-17\cover.jpg` |
| 上传探针 | `wechat-ready-17\upload-test-tiny.jpg` |
| 正文图 | `wechat-ready-17\fig1.jpg` … `fig5.jpg`；§一 长文用 `fig-distance.jpg` |
| 封面（勿优先） | `sovereign-ai-17-cover-wechat.jpg`（可能 >64KB） |

## AI-18 文件列表（推荐）

`git pull` 后：

```text
assets\wechat-ready-18\cover.jpg
assets\wechat-ready-18\fig3.jpg   # §二 设计流程
assets\wechat-ready-18\fig1.jpg   # §三 五大支柱（14–18）
assets\wechat-ready-18\fig4.jpg   # §三 health + ask.jsonl
assets\wechat-ready-18\fig2.jpg   # serve UI 示意（可选）
assets\wechat-ready-18\fig5.jpg   # audit vs eval
```

Dev 重生成：`python scripts/prepare-wechat-images.py 18`

## AI-19 文件列表（推荐）

```text
assets\wechat-ready-19\cover.jpg
assets\wechat-ready-19\fig2.jpg   # §一 检查项
assets\wechat-ready-19\fig3.jpg   # §二 如何实现
assets\wechat-ready-19\fig1.jpg   # §三 终端
```

## 031 文件列表（推荐）

```text
assets\wechat-ready-031\cover.jpg   # 封面（900×506，约 72KB）
assets\wechat-ready-031\fig1.jpg    # 开篇：单问 2/2 vs 应用 0/2
assets\wechat-ready-031\fig2.jpg    # §一 两种问法两条路
assets\wechat-ready-031\fig3.jpg    # §二 应用两道关口
assets\wechat-ready-031\fig4.jpg    # §三 该改哪里
```

正文：`docs\journal\031-application-stage-c-zero-wechat-body.txt`
重生成：`python scripts\render-wechat-031-figures.py && python scripts\render-wechat-031-cover.py`