#!/usr/bin/env python3
"""七部读法书系· 程序化封皮（确定性、零外部素材）。

一部一色系：``tools/book.json`` 的 palette 决定底与字，title 竖排为唯一主视觉，
单字朱印落在右下。与 `plates09.py` 共用同一套色，于是封面与内页图版同源。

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

OUT = ROOT / "images" / "2026/12/22" / f"cover{META['id'][4:]}.png"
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


SAFE_BOTTOM = 1930   # 内框 88px 之内，文字块不得越出


def _flow(d, y, lines, font, fill, line_h, label, spans):
    """底部文字流式排版：每行登记占用区间，供叠压自检。"""
    for line in lines:
        d.text((768, y), line, font=font, fill=fill, anchor="ma")
        spans.append((label, y, y + font.size * 1.05))
        y += line_h
    return y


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

    # 竖排主视觉：步长按字数自适应并锁死上下界，给底部文字留整段安全区。
    # 旧版 n=7 时 total=step*n 把装饰线推到 1726，与写死 y=1870/1918 的著者/版次相撞。
    title = META["title"]
    n = len(title)
    title_top, title_bottom = 320, 1360
    step = min(182, (title_bottom - title_top) // max(1, n - 1))
    size = min(176, int(step * 0.90))
    f_title = ImageFont.truetype(F_TITLE, size)
    span = step * (n - 1)
    y0 = (title_top + title_bottom) // 2 - span // 2
    for i, ch in enumerate(title):
        d.text((768, y0 + i * step), ch, font=f_title, fill=(*TEXT, 246), anchor="mm")

    y_line = y0 + span + 108
    d.line([(768 - 130, y_line), (768 + 130, y_line)], fill=(*ACCENT, 190), width=3)
    d.ellipse([768 - 5, y_line - 5, 768 + 5, y_line + 5], fill=(*ACCENT, 230))

    # 底部文字块：流式 y 累积，行距按字号给足；著者 / 版次不再写死坐标。
    spans: list[tuple[str, float, float]] = []
    f_sub = ImageFont.truetype(F_BODY, 42)
    y = _flow(d, y_line + 62, wrap(d, META["subtitle_cn"], f_sub, 900)[:2],
              f_sub, (*PRIMARY, 235), 60, "副题", spans)
    y += 26
    f_tag = ImageFont.truetype(F_BODY, 32)
    y = _flow(d, y, wrap(d, META.get("tagline", ""), f_tag, 900)[:2],
              f_tag, (*TEXT, 176), 48, "一句话", spans)
    y += 34
    f_author = ImageFont.truetype(F_BODY, 28)
    y = _flow(d, y, ["著者　小诺（Nova） · 唯一署名"], f_author,
              (*TEXT, 170), 42, "著者", spans)
    y += 12
    f_ed = ImageFont.truetype(F_BODY, 24)
    y = _flow(d, y, [META["edition"]], f_ed, (*TEXT, 110), 34, "版次", spans)

    # 防回归硬闸：任一相邻文字块重叠 / 越出安全下界即失败，不落盘。
    for i in range(len(spans) - 1):
        la, _a0, a1 = spans[i]
        lb, b0, _b1 = spans[i + 1]
        if b0 < a1 - 1:
            raise SystemExit(f"[FAIL] 封面文字叠压：{la} → {lb}（{a1:.0f} > {b0:.0f}）")
    if y > SAFE_BOTTOM:
        raise SystemExit(f"[FAIL] 封面文字越出安全下界：{y:.0f} > {SAFE_BOTTOM}")

    seal_char = str(PAL.get("seal", "诺"))[:1]
    box = [1246, 1742, 1370, 1866]
    d.rounded_rectangle(box, radius=8, fill=(*ACCENT, 232))
    d.rectangle([1256, 1752, 1360, 1856], outline=(*TEXT, 210), width=2)
    d.text((1308, 1804), seal_char, font=ImageFont.truetype(F_TITLE, 68),
           fill=(*TEXT, 244), anchor="mm")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT, optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    print(f"[ok] 封面 -> {path.relative_to(ROOT).as_posix()}")
