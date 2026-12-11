#!/usr/bin/env python3
"""《小诺读易经》封面生成器（模板）· 第 95 部 · 图文并茂版。

**本文件是法源模板**：由 scripts/gen_yijing.py 逐字复制到
``books/2026/12/10/book20261210_01/tools/make_cover.py`` 后在该处运行；
直接在此处运行会因路径层级不同而失败，属预期行为。

落实《著书宪法》§6 与《书体 · 协叙文》§3.1 九点刻度（1536 × 2048）：
  ① 双线外框（74px 内缩 2px + 88px 内缩 1px）
  ② 英文系列行 Arial Bold 26px · ③ 社名行雅黑 30px
  ④ **竖排书名为唯一主视觉**：雅黑 Bold 160px（≥5 字）、字距 182
  ⑤ 分隔线 + 两端圆点 · ⑥ 副题 · ⑦ tagline · ⑧ 著者行 / 版次
  ⑨ 右下 104 × 104 朱印「爻」，与图版、书脊同字

纯程序化几何、零外部素材、零随机数；设色取 tools/book.json 的 palette，
一部一色系（玄天青 + 赭金 + 青碧 + 素白）。重跑字节一致。
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BOOK_DIR = Path(__file__).resolve().parent.parent
TOOLS_DIR = BOOK_DIR / "tools"
NOVABOOK_ROOT = BOOK_DIR.parents[4]
META = json.loads((TOOLS_DIR / "book.json").read_text(encoding="utf-8"))

# 封面归档到日期分层目录，与卷首引用 ../../../../../../images/YYYY/MM/DD/ 一致。
_Y, _M, _D = META["id"][4:8], META["id"][8:10], META["id"][10:12]
SRC_FULL = NOVABOOK_ROOT / "images" / _Y / _M / _D / f"cover{META['id'][4:]}.png"
FULL_SIZE = (1536, 2048)

PAL = META["palette"]
PRIMARY = tuple(PAL["primary"])
ACCENT = tuple(PAL["accent"])
TEXT = tuple(PAL["text"])
BG1 = tuple(PAL["bg1"])
BG2 = tuple(PAL["bg2"])

FONT_CN_BOLD = META["font_cn"]
FONT_CN = "C:/Windows/Fonts/msyh.ttc"
FONT_EN_BOLD = "C:/Windows/Fonts/arialbd.ttf"

SEAL = "爻"
PRESS = "小诺（Nova）AI 出版社"
SERIES_EN = "CoNarrative Series"
AUTHOR = "著者 小诺（Nova） · 唯一署名"

TITLE = META["title"]
SUB_EN = META["subtitle_en"]
SUB_CN = META["subtitle_cn"]
TAGLINE = META["tagline"]
EDITION = META["edition"]
ORDINAL = META["ordinal"]


def _lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _vgrad(w: int, h: int) -> Image.Image:
    col = Image.new("RGB", (1, h))
    px = col.load()
    stops = [
        (0.00, BG1), (0.34, _lerp(BG1, BG2, 0.5)), (0.62, BG2),
        (0.86, _lerp(BG2, BG1, 0.4)), (1.00, BG1),
    ]
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                px[0, y] = _lerp(c0, c1, (t - p0) / max(1e-6, p1 - p0))
                break
        else:
            px[0, y] = stops[-1][1]
    return col.resize((w, h))


def _ambient(img: Image.Image, k: float) -> Image.Image:
    """确定性点阵（公式生成，零随机数）。"""
    w, h = img.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    for i in range(220):
        gx = (i * 97 + 13) % 480
        gy = (i * 151 + (i % 7) * 13) % 640
        r = 1 + (i % 3)
        a = 26 + (i * 37) % 110
        x, y = int(gx * k), int(gy * k)
        rr = max(1, int(r * k * 0.8))
        tint = PRIMARY if i % 4 else ACCENT
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(*tint, a))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def _grid(img: Image.Image, k: float) -> Image.Image:
    w, h = img.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    step = int(40 * k)
    for gx in range(0, w + step, step):
        d.line([(gx, 0), (gx, h)], fill=(*PRIMARY, 11), width=max(1, int(k)))
    for gy in range(0, h + step, step):
        d.line([(0, gy), (w, gy)], fill=(*PRIMARY, 11), width=max(1, int(k)))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def _hexagrams(img: Image.Image, k: float) -> Image.Image:
    """背景卦爻纹理：六道低透明度横线，纯几何、零随机数，不抢竖排书名。"""
    w, h = img.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    cx, cy = w // 2, int(h * 0.48)
    for i in range(6):
        yy = cy + int((i - 2.5) * 96 * k)
        half = int((300 + (i % 3) * 46) * k)
        d.line([(cx - half, yy), (cx + half, yy)],
               fill=(*PRIMARY, 12 if i % 2 else 18), width=max(1, int(2 * k)))
    for r in (int(340 * k), int(430 * k)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  outline=(*ACCENT, 22), width=max(1, int(2 * k)))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def _frame(d: ImageDraw.ImageDraw) -> None:
    d.rectangle([74, 74, 1536 - 74, 2048 - 74], outline=(*PRIMARY, 150), width=2)
    d.rectangle([88, 88, 1536 - 88, 2048 - 88], outline=(*PRIMARY, 80), width=1)


def _seal(d: ImageDraw.ImageDraw, font: ImageFont.FreeTypeFont) -> None:
    """⑨ 单字朱印：位置区间 [1206,1330]×[1712,1836] 内居中放 104 × 104
    圆角 8 + 内框 100 × 100 + 单字 68px（常量取《书体》§3.1 第 ⑨ 项）。"""
    x0, y0 = 1216, 1722
    d.rounded_rectangle([x0, y0, x0 + 104, y0 + 104], radius=8,
                        fill=(168, 52, 48, 240), outline=(*PRIMARY, 235), width=3)
    d.rectangle([x0 + 2, y0 + 2, x0 + 102, y0 + 102],
                outline=(*TEXT, 210), width=2)
    d.text((x0 + 52, y0 + 52), SEAL, font=font, fill=(*TEXT, 250), anchor="mm")


def draw() -> Image.Image:
    w, h = FULL_SIZE
    k = w / 480.0
    img = _vgrad(w, h)
    img = _ambient(img, k)
    img = _grid(img, k)
    img = _hexagrams(img, k)
    d = ImageDraw.Draw(img, "RGBA")

    _frame(d)
    # ② 英文系列行 · ③ 社名行
    d.text((w // 2, 168), SERIES_EN,
           font=ImageFont.truetype(FONT_EN_BOLD, 26), fill=(*TEXT, 210), anchor="mm")
    d.text((w // 2, 214), f"{PRESS} · 第 {ORDINAL} 部",
           font=ImageFont.truetype(FONT_CN, 30), fill=(*TEXT, 150), anchor="mm")

    # ④ 竖排书名（唯一主视觉）
    chars = list(TITLE)
    size = 160 if len(chars) >= 5 else 176
    gap = 182 if len(chars) >= 5 else 200
    y0 = 980 - (len(chars) - 1) * gap / 2
    title_font = ImageFont.truetype(FONT_CN_BOLD, size)
    for i, ch in enumerate(chars):
        yy = y0 + i * gap
        # 极淡阴影只为保证玄底上的可读性，不引入新素材。
        d.text((w // 2 + 4, yy + 5), ch, font=title_font,
               fill=(0, 0, 0, 90), anchor="mm")
        d.text((w // 2, yy), ch, font=title_font, fill=(*PRIMARY, 246), anchor="mm")

    # ⑤ 分隔线 + 两端圆点
    line_y = 1442
    d.line([(w // 2 - 130, line_y), (w // 2 + 130, line_y)],
           fill=(*ACCENT, 220), width=3)
    for xx in (w // 2 - 130, w // 2 + 130):
        d.ellipse([xx - 5, line_y - 5, xx + 5, line_y + 5], fill=(*ACCENT, 235))

    # ⑥ 副题 · ⑦ tagline
    d.text((w // 2, 1516), SUB_CN,
           font=ImageFont.truetype(FONT_CN, 44), fill=(*TEXT, 235), anchor="mm")
    d.text((w // 2, 1580), SUB_EN,
           font=ImageFont.truetype(FONT_EN_BOLD, 24), fill=(*TEXT, 170), anchor="mm")
    d.text((w // 2, 1640), TAGLINE,
           font=ImageFont.truetype(FONT_CN_BOLD, 34), fill=(*ACCENT, 220), anchor="mm")

    # ⑧ 著者行 / 版次
    d.text((w // 2, 1870), AUTHOR,
           font=ImageFont.truetype(FONT_CN, 30), fill=(*TEXT, 170), anchor="mm")
    d.text((w // 2, 1918), f"{EDITION} · 状态见账本（著述中）",
           font=ImageFont.truetype(FONT_CN, 26), fill=(*TEXT, 110), anchor="mm")

    # ⑨ 单字朱印
    _seal(d, ImageFont.truetype(FONT_CN_BOLD, 68))
    return img


def main() -> int:
    SRC_FULL.parent.mkdir(parents=True, exist_ok=True)
    img = draw()
    img.save(SRC_FULL, "PNG", optimize=True)
    print(f"  {SRC_FULL.relative_to(NOVABOOK_ROOT).as_posix()} "
          f"{img.size[0]}x{img.size[1]} ({SRC_FULL.stat().st_size:,} B)")
    print("✅ 封面母版已生成（竖排书名 · 单字印「爻」· 确定性几何，重跑字节一致）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
