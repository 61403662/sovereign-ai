# 封面底图：国会听证公开照片

专题稿 `022` 封面使用 **真实公开照片 + 标题叠字**（脚本 `scripts/render-wechat-022-cover-overlay.py`）。

## 推荐来源（Wikimedia Commons，需署名）

1. 浏览器打开 Commons 分类 **Jen-Hsun Huang in 2026**，选听证现场图，例如：  
   `Jensen Huang testifying before the COMMITTEE ON BANKING, HOUSING, AND URBAN AFFAIRS (3 December 2026).jpg`  
   或同名 **(cropped).jpg**（竖构图，适合裁切封面）。

2. 下载原图后保存为本目录其一（文件名固定，脚本默认识别）：
   - `jensen-huang-senate-2026.jpg`
   - `jensen-huang-senate-2026-cropped.jpg`

3. 在该文件 Commons 页面查看 **许可协议**（常见 **CC BY-SA 4.0**）与 **摄影师署名**，记入公众号文末或图注。

**勿** 直接使用 AP/Reuters/UPI 等 **需单独授权** 的图库，除非你已购买许可。

## Deploy 上生成封面

```powershell
cd E:\sovereign-ai-repo
# 照片已放到 assets\source\jensen-huang-senate-2026.jpg 后：
.\.venv\Scripts\python.exe .\scripts\render-wechat-022-cover-overlay.py
.\.venv\Scripts\python.exe .\scripts\prepare-wechat-images.py 022
```

公众号头图：`assets\wechat-ready-022\cover.jpg`（需先有 `sovereign-ai-022-cover-v1.jpg`）。

## 若 Commons 下不动

浏览器另存为 → 放到 `assets\source\`，或（**直链**，Deploy 上 `curl.exe` 通常比 Commons 页面更稳）：

```powershell
# 全幅
curl.exe -fL -o assets\source\jensen-huang-senate-2026.jpg "https://upload.wikimedia.org/wikipedia/commons/3/3e/Jensen_Huang_testifying_before_the_COMMITTEE_ON_BANKING%2C_HOUSING%2C_AND_URBAN_AFFAIRS_%283_December_2026%29.jpg"

# 竖裁切（更适合封面）
curl.exe -fL -o assets\source\jensen-huang-senate-2026-cropped.jpg "https://commons.wikimedia.org/wiki/Special:FilePath/Jensen_Huang_testifying_before_the_COMMITTEE_ON_BANKING,_HOUSING,_AND_URBAN_AFFAIRS_(3_December_2026)_(cropped).jpg"
```

（开发机曾验证直链 URL 正确，但 `upload.wikimedia.org` 下载 60s 超时；封面需在能访问 Wikimedia 的环境完成。）