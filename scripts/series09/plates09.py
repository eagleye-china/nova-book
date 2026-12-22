"""七部读法图版层：在清单02 确定性引擎上新增七部物象母题。

只新增母题键，不改写 series02/plates02.py 既有绘制逻辑；渲染引擎
（纸底 + 竖排题诗首句 + 单字印 + 安全边 32px + 900x620）完全共用。
母题 + seed(seq*1000+no) + 竖排题诗首句三重保证章级零同图（宪法 §5.3）。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import series08.plates08 as p8
from series02.plates02 import c


def m_balance(rng, pal):
    """局：一根横杆、两端悬盘、中央支点。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [
        f'<path d="M180 250 H600" stroke="{c(ink,0.6)}" stroke-width="7"/>',
        f'<path d="M390 250 L360 430 H420 Z" fill="{c(mid,0.30)}" stroke="{c(ink,0.5)}" stroke-width="2"/>',
    ]
    for x in (240, 540):
        drop = rng(40, 110)
        out.append(f'<path d="M{x} 250 V{300+drop}" stroke="{c(ink,0.35)}" stroke-width="2"/>')
        out.append(f'<path d="M{x-52} {300+drop} Q{x} {340+drop} {x+52} {300+drop} Z" '
                   f'fill="{c(acc,0.38)}" stroke="{c(ink,0.5)}" stroke-width="2"/>')
    for _i in range(4):
        out.append(f'<circle cx="{rng(200,580)}" cy="{rng(140,210)}" r="{rng(3,8)}" '
                   f'fill="{c(acc,0.35)}"/>')
    return "\n".join(out)


def m_trace(rng, pal):
    """痕：素纸上的折线、淡墨圈与一枚方印。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="70" y="90" width="640" height="420" rx="4" '
           f'fill="{c(mid,0.10)}" stroke="{c(ink,0.35)}" stroke-width="2"/>']
    for i in range(3):
        y = 170 + i * 120
        out.append(f'<path d="M100 {y} Q{rng(300,500)} {y+rng(-24,24)} 680 {y}" '
                   f'fill="none" stroke="{c(ink,0.18)}" stroke-width="2"/>')
    for _ in range(7):
        out.append(f'<circle cx="{rng(110,670)}" cy="{rng(120,480)}" r="{rng(10,26)}" '
                   f'fill="none" stroke="{c(acc,0.28)}" stroke-width="2"/>')
    out.append(f'<rect x="560" y="390" width="86" height="86" rx="6" '
               f'fill="none" stroke="{c(acc,0.72)}" stroke-width="5"/>')
    return "\n".join(out)


def m_confluence(rng, pal):
    """汇：数条细流从左上汇入右侧一道宽流。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = []
    for i in range(6):
        y0 = 130 + i * 62
        cx = rng(330, 430)
        out.append(f'<path d="M90 {y0} Q{cx} {y0+rng(-40,40)} 560 320" fill="none" '
                   f'stroke="{c(mid,0.55)}" stroke-width="{rng(2,5)}"/>')
    out.append(f'<path d="M560 260 Q660 300 760 310 Q660 330 560 380 Z" '
               f'fill="{c(acc,0.35)}" stroke="{c(ink,0.45)}" stroke-width="2"/>')
    for _ in range(9):
        out.append(f'<circle cx="{rng(110,540)}" cy="{rng(130,470)}" r="{rng(2,6)}" '
                   f'fill="{c(acc,0.35)}"/>')
    return "\n".join(out)


def m_milestone(rng, pal):
    """程：向远处收窄的路与两侧里程短桩。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<path d="M110 500 L350 160 H430 L670 500 Z" fill="{c(mid,0.16)}" '
           f'stroke="{c(ink,0.45)}" stroke-width="2"/>']
    for i in range(6):
        y = 470 - i * 54
        w = 30 - i * 3
        out.append(f'<rect x="{130+i*18}" y="{y}" width="{w}" height="30" rx="3" '
                   f'fill="{c(acc,0.48)}"/>')
        out.append(f'<rect x="{650-i*18-w}" y="{y}" width="{w}" height="30" rx="3" '
                   f'fill="{c(acc,0.48)}"/>')
    out.append(f'<circle cx="390" cy="150" r="{rng(14,26)}" fill="none" '
               f'stroke="{c(acc,0.7)}" stroke-width="4"/>')
    return "\n".join(out)


def m_contour(rng, pal):
    """势：一组不等距等高线，右侧留一道缺口。"""
    _ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = []
    for i in range(7):
        amp = 14 + i * 7
        y = 220 + i * 30
        out.append(f'<path d="M60 {y} Q200 {y-amp} 340 {y} T620 {y} '
                   f'L620 {y+18}" fill="none" stroke="{c(mid,0.30+0.05*(i%3))}" '
                   f'stroke-width="2"/>')
    out.append(f'<path d="M620 210 V400" stroke="{c(acc,0.65)}" stroke-width="6"/>')
    for _ in range(6):
        out.append(f'<circle cx="{rng(90,600)}" cy="{rng(170,480)}" r="{rng(3,7)}" '
                   f'fill="{c(acc,0.35)}"/>')
    return "\n".join(out)


def m_plain(rng, pal):
    """朴：一块未雕的素坯与三道浅纹。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="210" y="130" width="380" height="360" rx="18" '
           f'fill="{c(mid,0.20)}" stroke="{c(ink,0.55)}" stroke-width="3"/>']
    for i in range(3):
        y = 210 + i * 100
        out.append(f'<path d="M250 {y} Q{rng(380,440)} {y+rng(-14,14)} 550 {y}" '
                   f'fill="none" stroke="{c(ink,0.22)}" stroke-width="2"/>')
    for _ in range(5):
        out.append(f'<circle cx="{rng(240,560)}" cy="{rng(160,470)}" r="{rng(2,5)}" '
                   f'fill="{c(acc,0.30)}"/>')
    return "\n".join(out)


def m_turn(rng, pal):
    """转：一条折返回的弧线与转折处的一点。"""
    _ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [
        f'<path d="M100 400 Q300 120 540 240 Q680 310 600 440" fill="none" '
        f'stroke="{c(mid,0.60)}" stroke-width="6"/>',
        f'<path d="M600 440 L560 400 M600 440 L640 400" stroke="{c(acc,0.7)}" stroke-width="5"/>',
    ]
    for _i in range(8):
        out.append(f'<circle cx="{rng(120,620)}" cy="{rng(140,470)}" r="{rng(3,9)}" '
                   f'fill="none" stroke="{c(acc,0.28)}" stroke-width="2"/>')
    out.append(f'<circle cx="540" cy="240" r="{rng(8,16)}" fill="{c(acc,0.55)}"/>')
    return "\n".join(out)


NEW_MOTIFS = {
    "balance": m_balance, "trace": m_trace, "confluence": m_confluence,
    "milestone": m_milestone, "contour": m_contour, "plain": m_plain, "turn": m_turn,
}
MOTIFS = {**p8.MOTIFS, **NEW_MOTIFS}


def render_plate(no, title, line, motif, seed, pal):
    """复用清单02 引擎绘制全部母题；新增母题临时注入后委托引擎。"""
    if motif not in MOTIFS:
        raise KeyError(f"未知图版母题：{motif}")
    base = p8.p2.MOTIFS
    p8.p2.MOTIFS = MOTIFS
    try:
        return p8.p2.render_plate(no, title, line, motif, seed, pal)
    finally:
        p8.p2.MOTIFS = base


__all__ = ["MOTIFS", "render_plate"]
