#!/usr/bin/env python3
"""数之器书系《十进制计算机》· 程序化封皮（确定性、零外部素材）。

一部一色系：``tools/book.json`` 的 palette 决定底与字，title 竖排为唯一主视觉，
单字朱印落在右下。与 `plates02.py` 共用同一套色，于是封面与内页图版同源。

产物：``<nova-book>/images/cover<id>.png``（1536×2048）。
重跑字节一致：无随机数、无时间戳、字体路径写死。
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BOOK_DIR = Path(__file__).resolve().parent.parent
TOOLS_DIR = BOOK_DIR / "tools"
ROOT = BOOK_DIR.parents[4]
META = json.loads((TOOLS_DIR / "book.json").read_text(encoding="utf-8"))

OUT = ROOT / "images" / "2026/12/04" / f"cover{META['id'][4:]}.png"
SIZE = (1536, 2048)
PAL = META["palette"]
BG1, BG2 = tuple(PAL["bg1"]), tuple(PAL["bg2"])
PRIMARY, ACCENT, TEXT = tuple(PAL["primary"]), tuple(PAL["accent"]), tuple(PAL["text"])

F_TITLE = "C:/Windows/Fonts/msyhbd.ttc"
F_BODY = "C:/Windows/Fonts/msyh.ttc"
F_EN = "C:/Windows/Fonts/arialbd.ttf"


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(w: int, h: int) -> Image.Image:
    col = Image.new("RGB", (1, h))
    px = col.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = lerp(BG1, BG2, t**0.86)
    return col.resize((w, h), Image.BILINEAR)


def spaced(draw: ImageDraw.ImageDraw, xy, text, font, fill, gap):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill, anchor="lm")
        x += draw.textlength(ch, font=font) + gap


def wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=font) > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def build() -> Path:
    img = gradient(*SIZE).convert("RGBA")
    glow = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([300, 260, 1240, 1500], fill=(*PRIMARY, 26))
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    img = Image.alpha_composite(img, glow)
    d = ImageDraw.Draw(img)

    d.rectangle([74, 74, SIZE[0] - 74, SIZE[1] - 74], outline=(*PRIMARY, 70), width=2)
    d.rectangle([88, 88, SIZE[0] - 88, SIZE[1] - 88], outline=(*PRIMARY, 26), width=1)

    f_series = ImageFont.truetype(F_EN, 26)
    f_ord = ImageFont.truetype(F_BODY, 30)
    spaced(d, (768 - 236, 168), "NOVA  PRESS  ·  CONARRATIVE", f_series, (*PRIMARY, 210), 4)
    d.text((768, 214), f"小诺（Nova）AI 出版社 · {META.get('series', '协叙文书系')} · 第 {META['ordinal']} 部",
           font=f_ord, fill=(*TEXT, 150), anchor="mm")

    title = META["title"]
    n = len(title)
    step = 200 if n <= 4 else 182
    size = 176 if n <= 4 else 160
    f_title = ImageFont.truetype(F_TITLE, size)
    total = step * n
    y0 = 980 - total // 2 + step // 2
    for i, ch in enumerate(title):
        d.text((768, y0 + i * step), ch, font=f_title, fill=(*TEXT, 246), anchor="mm")

    y_line = y0 + total + 18
    d.line([(768 - 130, y_line), (768 + 130, y_line)], fill=(*ACCENT, 190), width=3)
    d.ellipse([768 - 5, y_line - 5, 768 + 5, y_line + 5], fill=(*ACCENT, 230))

    f_sub = ImageFont.truetype(F_BODY, 44)
    sub_lines = wrap(d, META["subtitle_cn"], f_sub, 1000)[:3]
    y = y_line + 62
    for line in sub_lines:
        d.text((768, y), line, font=f_sub, fill=(*PRIMARY, 235), anchor="ma")
        y += 62

    f_tag = ImageFont.truetype(F_BODY, 34)
    tag_lines = wrap(d, META.get("tagline", ""), f_tag, 1000)[:2]
    y += 14
    for line in tag_lines:
        d.text((768, y), line, font=f_tag, fill=(*TEXT, 176), anchor="ma")
        y += 50

    f_author = ImageFont.truetype(F_BODY, 30)
    d.text((768, 1870), "著者　小诺（Nova） · 唯一署名", font=f_author,
           fill=(*TEXT, 170), anchor="mm")
    d.text((768, 1918), META["edition"], font=ImageFont.truetype(F_BODY, 26),
           fill=(*TEXT, 110), anchor="mm")

    seal_char = str(PAL.get("seal", "诺"))[:1]
    box = [1206, 1712, 1330, 1836]
    d.rounded_rectangle(box, radius=8, fill=(*ACCENT, 232))
    d.rectangle([1216, 1722, 1320, 1826], outline=(*TEXT, 210), width=2)
    d.text((1268, 1774), seal_char, font=ImageFont.truetype(F_TITLE, 68),
           fill=(*TEXT, 244), anchor="mm")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT, optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    print(f"[ok] 封面 -> {path.relative_to(ROOT).as_posix()}")
