"""《十进制计算机》图版层：六种原创「数器」母题，复用清单02 的确定性引擎。

只 **新增** 母题键，不改写 `series02/plates02.py` 任何既有绘制逻辑；
渲染引擎（纸底 + 竖排题诗首句 + 单字印 + 安全边 32px + 900×620）完全共用，
因此题图契约与书体 §3.4 逐字一致。

新增母题（全部取自十进制计算之物象，零外部素材、零随机数、重跑字节一致）：
    rods   算筹：竹筹纵排成十位，一束一束立在案上
    gear   齿轮：一列铜齿咬合，齿数按十递增
    dial   度盘：圆盘刻度分十格，指针停在某一格
    grid   位格：十行十列的方格，若干格被点亮
    wire   绕线：继电器与铜线，接点开合成十进制进位
    ledger 账簿：账页上的十进位数列，一笔一笔往下记

约束：主体一律止于 x ≤ 752，让出右侧 88px 题跋栏；底边让出 510 起的标题带。
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import series02.plates02 as p2  # noqa: E402
from series02.plates02 import W, c  # noqa: E402


def m_rods(rng, pal):
    """算筹：一束束竹筹纵排，按十位分组立在案上。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="0" y="470" width="760" height="150" fill="{c(mid, 0.16)}"/>']
    for g in range(9):
        gx = 40 + g * 80
        h = rng(120, 300)
        base = 470
        for k in range(1 + g % 3):
            x = gx + k * 16
            out.append(
                f'<rect x="{x}" y="{base - h}" width="7" height="{h}" rx="3" '
                f'fill="{c(mid, 0.42)}" stroke="{c(ink, 0.55)}" stroke-width="1"/>'
            )
        out.append(
            f'<path d="M{gx - 4} {base} H{gx + 62}" stroke="{c(acc, 0.5)}" stroke-width="1.4"/>'
        )
    out.append(f'<path d="M0 470 H760" stroke="{c(ink, 0.65)}" stroke-width="2"/>')
    return "\n".join(out)


def m_gear(rng, pal):
    """齿轮：一列铜齿咬合，齿数按十递增。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = []
    cx = 90
    for i in range(7):
        r = 34 + i * 11
        cy = 470 - r
        teeth = 10 + i * 2
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c(mid, 0.30)}" '
            f'stroke="{c(ink, 0.62)}" stroke-width="1.6"/>'
        )
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r - 12}" fill="none" '
            f'stroke="{c(acc, 0.55)}" stroke-width="1.2"/>'
        )
        import math
        for t in range(teeth):
            a = 2 * math.pi * t / teeth
            tx = cx + r * math.cos(a)
            ty = cy + r * math.sin(a)
            out.append(
                f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="3.4" fill="{c(acc, 0.7)}"/>'
            )
        cx += r + 40
    return "\n".join(out)


def m_dial(rng, pal):
    """度盘：圆盘分十格，指针停在某一格。"""
    import math
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    cx, cy, r = 380, 280, 210
    out = [
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c(mid, 0.22)}" '
        f'stroke="{c(ink, 0.65)}" stroke-width="2"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r - 24}" fill="none" '
        f'stroke="{c(ink, 0.35)}" stroke-width="1"/>',
    ]
    for i in range(10):
        a = -math.pi / 2 + 2 * math.pi * i / 10
        x1 = cx + (r - 30) * math.cos(a)
        y1 = cy + (r - 30) * math.sin(a)
        x2 = cx + (r - 4) * math.cos(a)
        y2 = cy + (r - 4) * math.sin(a)
        out.append(
            f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" '
            f'stroke="{c(acc, 0.75)}" stroke-width="2.4"/>'
        )
        tx = cx + (r - 58) * math.cos(a)
        ty = cy + (r - 58) * math.sin(a)
        out.append(
            f'<text x="{tx:.1f}" y="{ty:.1f}" font-family="serif" font-size="26" '
            f'text-anchor="middle" fill="{c(ink, 0.7)}">{i}</text>'
        )
    stop = rng(0, 9)
    a = -math.pi / 2 + 2 * math.pi * stop / 10
    px = cx + (r - 70) * math.cos(a)
    py = cy + (r - 70) * math.sin(a)
    out.append(
        f'<path d="M{cx} {cy} L{px:.1f} {py:.1f}" stroke="{c(acc, 0.9)}" stroke-width="3"/>'
    )
    out.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{c(acc, 0.9)}"/>')
    return "\n".join(out)


def m_grid(rng, pal):
    """位格：十行十列的方格，若干格被点亮。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = []
    x0, y0, cell = 40, 60, 46
    for row in range(10):
        for col in range(10):
            x = x0 + col * cell
            y = y0 + row * cell
            lit = (row * 7 + col * 3 + rng(0, 2)) % 5 == 0
            out.append(
                f'<rect x="{x}" y="{y}" width="{cell - 4}" height="{cell - 4}" rx="2" '
                f'fill="{c(acc, 0.62) if lit else c(mid, 0.14)}" '
                f'stroke="{c(ink, 0.32)}" stroke-width="1"/>'
            )
    return "\n".join(out)


def m_wire(rng, pal):
    """绕线：继电器与铜线，接点开合成十进制进位。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="0" y="470" width="760" height="150" fill="{c(mid, 0.16)}"/>']
    for i in range(6):
        bx = 50 + i * 118
        out.append(
            f'<rect x="{bx}" y="330" width="70" height="120" rx="6" '
            f'fill="{c(mid, 0.30)}" stroke="{c(ink, 0.6)}" stroke-width="1.6"/>'
        )
        out.append(
            f'<path d="M{bx + 12} 350 L{bx + 58} 350" stroke="{c(acc, 0.8)}" stroke-width="2.4"/>'
        )
        out.append(
            f'<circle cx="{bx + 35}" cy="330" r="7" fill="{c(acc, 0.85)}"/>'
        )
        if i < 5:
            nx = bx + 118
            out.append(
                f'<path d="M{bx + 70} 390 Q{(bx + 70 + nx) // 2} 250 {nx} 390" '
                f'fill="none" stroke="{c(ink, 0.5)}" stroke-width="1.6"/>'
            )
    out.append(f'<path d="M0 470 H760" stroke="{c(ink, 0.65)}" stroke-width="2"/>')
    return "\n".join(out)


def m_ledger(rng, pal):
    """账簿：账页上的十进位数列，一笔一笔往下记。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [
        f'<rect x="60" y="60" width="640" height="420" rx="4" '
        f'fill="{c(mid, 0.12)}" stroke="{c(ink, 0.5)}" stroke-width="1.6"/>'
    ]
    for r in range(9):
        y = 100 + r * 42
        out.append(
            f'<path d="M90 {y} H670" stroke="{c(ink, 0.24)}" stroke-width="1"/>'
        )
        for col in range(4):
            digit = rng(0, 9)
            x = 120 + col * 140
            out.append(
                f'<text x="{x}" y="{y - 8}" font-family="serif" font-size="24" '
                f'fill="{c(acc, 0.7) if col == 3 else c(ink, 0.62)}">{digit}</text>'
            )
    out.append(
        f'<path d="M660 80 V460" stroke="{c(acc, 0.45)}" stroke-width="1.4"/>'
    )
    return "\n".join(out)


NEW_MOTIFS = {
    "rods": m_rods,
    "gear": m_gear,
    "dial": m_dial,
    "grid": m_grid,
    "wire": m_wire,
    "ledger": m_ledger,
}

MOTIFS = {**p2.MOTIFS, **NEW_MOTIFS}


def render_plate(no: int, title: str, line: str, motif: str, seed: int, pal: dict) -> str:
    """转发清单02 引擎；只在渲染新母题时临时换表，事后复原，零污染共享表。"""
    if motif in p2.MOTIFS:
        return p2.render_plate(no, title, line, motif, seed, pal)
    base = p2.MOTIFS
    p2.MOTIFS = MOTIFS
    try:
        return p2.render_plate(no, title, line, motif, seed, pal)
    finally:
        p2.MOTIFS = base


__all__ = ["MOTIFS", "render_plate", "W"]
