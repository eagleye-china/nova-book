"""风物二部图版层：在清单02 确定性引擎上新增当代风物母题。

只新增母题键，不改写 series02/plates02.py 既有绘制逻辑；渲染引擎
（纸底 + 竖排题诗首句 + 单字印 + 安全边 32px + 900x620）完全共用。
母题 + seed(seq*1000+no) + 竖排题诗首句三重保证章级零同图。
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import series02.plates02 as p2
from series02.plates02 import W, c


def m_wheat(rng, pal):
    """麦垄：一束斜立麦穗，穗头点状排布。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = []
    for i in range(9):
        x = 90 + i * 84
        h = rng(230, 360)
        out.append(f'<path d="M{x} 500 Q{x+14} {500-h/2} {x+rng(-20,20)} {500-h}" '
                   f'fill="none" stroke="{c(mid,0.55)}" stroke-width="3"/>')
        for j in range(7):
            yy = 500 - h + j * 26
            out.append(f'<ellipse cx="{x+rng(-8,8)}" cy="{yy}" rx="6" ry="12" '
                       f'fill="{c(acc,0.55)}" stroke="{c(ink,0.4)}" stroke-width="1"/>')
    return "\n".join(out)


def m_flour(rng, pal):
    """粉粒：浅底上疏密不同的落粉点。"""
    mid, acc = pal["mid"], pal["accent"]
    out = [f'<rect x="40" y="80" width="690" height="380" rx="6" fill="{c(mid,0.09)}"/>']
    for i in range(90):
        out.append(f'<circle cx="{rng(60,710)}" cy="{rng(100,440)}" r="{rng(2,7)}" '
                   f'fill="{c(acc,0.30+0.02*(i%5))}"/>')
    return "\n".join(out)


def m_board(rng, pal):
    """案板：横向木纹与一道压痕。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="60" y="120" width="660" height="330" rx="10" '
           f'fill="{c(mid,0.18)}" stroke="{c(ink,0.5)}" stroke-width="2"/>']
    for i in range(7):
        y = 150 + i * 44
        out.append(f'<path d="M80 {y} Q400 {y+rng(-14,14)} 700 {y}" fill="none" '
                   f'stroke="{c(ink,0.28)}" stroke-width="2"/>')
    out.append(f'<path d="M100 300 H680" stroke="{c(acc,0.55)}" stroke-width="4"/>')
    return "\n".join(out)


def m_roller(rng, pal):
    """擀杖：一根横置圆棍与两侧手柄。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="150" y="270" width="480" height="66" rx="30" '
           f'fill="{c(mid,0.30)}" stroke="{c(ink,0.55)}" stroke-width="2"/>']
    for x in (100, 630):
        out.append(f'<rect x="{x}" y="286" width="60" height="34" rx="10" '
                   f'fill="{c(acc,0.55)}" stroke="{c(ink,0.5)}" stroke-width="2"/>')
    for i in range(6):
        x = 190 + i * 76
        out.append(f'<path d="M{x} 272 V334" stroke="{c(ink,0.22)}" stroke-width="2"/>')
    return "\n".join(out)


def m_pot(rng, pal):
    """汤锅：锅口椭圆、蒸汽三缕。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<ellipse cx="390" cy="330" rx="250" ry="70" fill="{c(mid,0.22)}" '
           f'stroke="{c(ink,0.55)}" stroke-width="3"/>',
           f'<path d="M140 330 Q150 470 390 470 Q630 470 640 330" fill="none" '
           f'stroke="{c(ink,0.5)}" stroke-width="3"/>']
    for i in range(3):
        x = 280 + i * 110
        out.append(f'<path d="M{x} 250 C{x-24} 210, {x+24} 190, {x} 150" fill="none" '
                   f'stroke="{c(acc,0.45)}" stroke-width="4"/>')
    return "\n".join(out)


def m_ember(rng, pal):
    """灶火：三层火苗与底部炭块。"""
    ink, acc = pal["ink"], pal["accent"]
    out = [f'<rect x="120" y="450" width="540" height="30" rx="8" fill="{c(ink,0.35)}"/>']
    for i in range(7):
        x = 150 + i * 82
        h = rng(120, 260)
        out.append(f'<path d="M{x} 450 Q{x-30} {450-h/2} {x} {450-h} '
                   f'Q{x+30} {450-h/2} {x} 450 Z" fill="{c(acc,0.42+0.04*(i%3))}" '
                   f'stroke="{c(ink,0.35)}" stroke-width="1.5"/>')
    return "\n".join(out)


def m_salt(rng, pal):
    """盐罐：一只矮罐与罐口散落的白点。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<path d="M330 430 L350 210 H470 L490 430 Z" fill="{c(mid,0.22)}" '
           f'stroke="{c(ink,0.55)}" stroke-width="2"/>',
           f'<rect x="340" y="190" width="140" height="26" rx="8" fill="{c(acc,0.5)}"/>']
    for i in range(24):
        out.append(f'<circle cx="{rng(300,520)}" cy="{rng(150,190)}" r="{rng(2,5)}" '
                   f'fill="{c(pal["paper"],0.75)}"/>')
    return "\n".join(out)


def m_table(rng, pal):
    """长席：一排矮桌与碗位。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="60" y="300" width="660" height="120" rx="8" '
           f'fill="{c(mid,0.20)}" stroke="{c(ink,0.5)}" stroke-width="2"/>']
    for i in range(6):
        x = 100 + i * 110
        out.append(f'<ellipse cx="{x}" cy="{310+rng(-4,4)}" rx="34" ry="12" '
                   f'fill="{c(acc,0.5)}" stroke="{c(ink,0.45)}" stroke-width="1.5"/>')
    return "\n".join(out)


def m_basket(rng, pal):
    """竹篮：编织网格与提梁。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<path d="M250 430 Q390 {470} 530 430 L500 250 H280 Z" '
           f'fill="{c(mid,0.18)}" stroke="{c(ink,0.5)}" stroke-width="2"/>',
           f'<path d="M290 250 Q390 130 490 250" fill="none" stroke="{c(acc,0.55)}" stroke-width="5"/>']
    for i in range(6):
        y = 280 + i * 26
        out.append(f'<path d="M{270+i*6} {y} H{530-i*6}" stroke="{c(ink,0.25)}" stroke-width="2"/>')
    return "\n".join(out)


def m_road(rng, pal):
    """来路：一条向远处收窄的路与两侧短桩。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<path d="M120 470 L360 150 H420 L660 470 Z" fill="{c(mid,0.16)}" '
           f'stroke="{c(ink,0.45)}" stroke-width="2"/>']
    for i in range(5):
        y = 440 - i * 62
        w = 24 - i * 3
        out.append(f'<rect x="{150+i*22}" y="{y}" width="{w}" height="34" rx="3" '
                   f'fill="{c(acc,0.5)}"/>')
        out.append(f'<rect x="{630-i*22}" y="{y}" width="{w}" height="34" rx="3" '
                   f'fill="{c(acc,0.5)}"/>')
    return "\n".join(out)


NEW_MOTIFS = {
    "wheat": m_wheat, "flour": m_flour, "board": m_board, "roller": m_roller,
    "pot": m_pot, "ember": m_ember, "salt": m_salt, "table": m_table,
    "basket": m_basket, "road": m_road,
}
MOTIFS = {**p2.MOTIFS, **NEW_MOTIFS}


def render_plate(no, title, line, motif, seed, pal):
    """复用清单02 引擎绘制新增母题；既有母题直接委托引擎。"""
    if motif in p2.MOTIFS:
        return p2.render_plate(no, title, line, motif, seed, pal)
    if motif not in MOTIFS:
        raise KeyError(f"未知图版母题：{motif}")
    base = p2.MOTIFS
    p2.MOTIFS = MOTIFS
    try:
        return p2.render_plate(no, title, line, motif, seed, pal)
    finally:
        p2.MOTIFS = base


__all__ = ["MOTIFS", "render_plate", "W"]
