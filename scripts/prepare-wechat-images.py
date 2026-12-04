"""Export WeChat-friendly JPEGs: cover <=60KB @ 900x383, body <=900KB width<=1080."""

from __future__ import annotations

import io
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def save_jpeg(im: Image.Image, path: Path, *, quality: int) -> int:
    im = im.convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    path.write_bytes(buf.getvalue())
    return buf.tell()


def save_under(path: Path, im: Image.Image, max_bytes: int) -> tuple[int, int]:
    im = im.convert("RGB")
    for q in range(88, 35, -5):
        size = save_jpeg(im, path, quality=q)
        if size <= max_bytes:
            return q, size
    return q, size


def main() -> int:
  prefix = (sys.argv[1] if len(sys.argv) > 1 else "17").strip()
  out = ASSETS / f"wechat-ready-{prefix}"
  out.mkdir(parents=True, exist_ok=True)

  cover_src = ASSETS / f"sovereign-ai-{prefix}-cover-v1.jpg"
  if cover_src.is_file():
    im = Image.open(cover_src).resize((900, 383), Image.LANCZOS)
    q, sz = save_under(out / "cover.jpg", im, 60 * 1024)
    print(f"cover.jpg q={q} {sz // 1024}KB")

  for tag in ("fig1", "fig2", "fig3", "fig4", "fig5", "fig-distance"):
    src = ASSETS / f"sovereign-ai-{prefix}-{tag}.jpg"
    if not src.is_file():
      continue
    im = Image.open(src)
    w, h = im.size
    if w > 1080:
      im = im.resize((1080, int(h * 1080 / w)), Image.LANCZOS)
    q, sz = save_under(out / f"{tag}.jpg", im, 900 * 1024)
    print(f"{tag}.jpg q={q} {sz // 1024}KB")

  # 1KB 探针图：测试「是否能上传任意 jpg」
  probe = Image.new("RGB", (200, 200), color=(240, 240, 240))
  save_jpeg(probe, out / "upload-test-tiny.jpg", quality=85)
  print(f"upload-test-tiny.jpg { (out / 'upload-test-tiny.jpg').stat().st_size } bytes")
  print(f"输出目录: {out}")
  return 0


if __name__ == "__main__":
  raise SystemExit(main())