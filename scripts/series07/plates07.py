"""夜行十部书系图版层：在清单02 确定性引擎上新增当代夜行母题。

只 **新增** 母题键，不改写 `series02/plates02.py` 与 `series06/plates06.py`
任何既有绘制逻辑；渲染引擎（纸底 + 竖排题诗首句 + 单字印 + 安全边 32px
+ 900×620）完全共用，题图契约与书体 §3.4 逐字一致。

新增母题全部取自十部书的物象：屏幕、节点、光纤、封条、齿轮、标尺、
炉火、灯柱、更鼓、尾灯。零外部素材、零随机数、重跑字节一致。
母题 + seed（seq*1000+no）+ 竖排题诗首句三重保证章级零同图。
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import series02.plates02 as p2  # noqa: E402
from series02.plates02 import W, c  # noqa: E402


def m_screen(rng, pal):
    """屏幕：一列终端窗，字符行明灭。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="40" y="70" width="690" height="400" rx="8" fill="{c(mid, 0.14)}" '
           f'stroke="{c(ink, 0.55)}" stroke-width="2"/>']
    out.append(f'<path d="M40 108 H730" stroke="{c(ink, 0.5)}" stroke-width="1.4"/>')
    for i in range(3):
        out.append(f'<circle cx="{62 + i * 20}" cy="89" r="5" fill="{c(acc, 0.6)}"/>')
    y = 140
    for row in range(9):
        x = 62
        for seg in range(1 + row % 5):
            w = rng(24, 120)
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="7" rx="2" '
                       f'fill="{c(acc if seg == 0 else mid, 0.42 + 0.04 * (seg % 3))}"/>')
            x += w + 14
            if x > 690:
                break
        y += 38
    return "\n".join(out)


def m_nodes(rng, pal):
    """节点：网状连线，若干点亮起。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    pts = [(90 + (i % 5) * 145, 110 + (i // 5) * 120 + rng(-18, 18)) for i in range(20)]
    out = []
    for i, (x, y) in enumerate(pts):
        for j in (i + 1, i + 5):
            if j < len(pts):
                x2, y2 = pts[j]
                out.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="{c(mid, 0.28)}" stroke-width="1"/>')
    for k, (x, y) in enumerate(pts):
        r = 9 if k % 4 == 0 else 5
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c(acc if k % 4 == 0 else mid, 0.66)}" '
                   f'stroke="{c(ink, 0.5)}" stroke-width="1"/>')
    return "\n".join(out)


def m_fiber(rng, pal):
    """光纤：一束曲线，端点发光。"""
    mid, acc = pal["mid"], pal["accent"]
    out = [f'<rect x="40" y="80" width="690" height="380" fill="{c(mid, 0.10)}"/>']
    for i in range(7):
        y = 120 + i * 52
        amp = rng(20, 60)
        out.append(f'<path d="M60 {y} C 260 {y - amp}, 480 {y + amp}, 710 {y}" '
                   f'fill="none" stroke="{c(acc, 0.40 + i * 0.03)}" stroke-width="3"/>')
        out.append(f'<circle cx="710" cy="{y}" r="7" fill="{c(acc, 0.8)}"/>')
    return "\n".join(out)


def m_seal(rng, pal):
    """封条：一排封签贴在箱体上，编号参差。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = []
    for i in range(5):
        x = 70 + i * 135
        h = rng(180, 260)
        out.append(f'<rect x="{x}" y="{470 - h}" width="86" height="{h}" rx="4" '
                   f'fill="{c(mid, 0.20)}" stroke="{c(ink, 0.45)}" stroke-width="1.5"/>')
        out.append(f'<rect x="{x + 10}" y="{470 - h + 20}" width="66" height="34" '
                   f'fill="{c(acc, 0.55)}"/>')
        for k in range(4):
            out.append(f'<path d="M{x + 14} {470 - h + 80 + k * 30} H{x + 72}" '
                       f'stroke="{c(mid, 0.5)}" stroke-width="2"/>')
    out.append(f'<path d="M40 470 H740" stroke="{c(ink, 0.6)}" stroke-width="2"/>')
    return "\n".join(out)


def m_gearline(rng, pal):
    """齿轮列：大小齿轮咬合，齿数递增。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = []
    cx = 110
    for i in range(6):
        r = 30 + i * 9
        cy = 300 + rng(-40, 40)
        teeth = 8 + i * 2
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c(mid, 0.26)}" '
                   f'stroke="{c(ink, 0.6)}" stroke-width="1.6"/>')
        for t in range(teeth):
            a = 2 * math.pi * t / teeth
            tx, ty = cx + r * math.cos(a), cy + r * math.sin(a)
            out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="3" fill="{c(acc, 0.7)}"/>')
        cx += r + 34
    return "\n".join(out)


def m_ruler(rng, pal):
    """标尺：一条主尺加游标，刻度密排。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="60" y="290" width="640" height="46" fill="{c(mid, 0.22)}" '
           f'stroke="{c(ink, 0.5)}" stroke-width="1.5"/>']
    for i in range(0, 641, 16):
        h = 30 if i % 80 == 0 else (18 if i % 40 == 0 else 10)
        out.append(f'<path d="M{60 + i} 290 V{290 + h}" stroke="{c(ink, 0.6)}" stroke-width="1"/>')
    vx = 60 + rng(80, 520)
    out.append(f'<rect x="{vx}" y="270" width="40" height="86" fill="{c(acc, 0.5)}" '
               f'stroke="{c(ink, 0.6)}" stroke-width="1.5"/>')
    out.append(f'<path d="M{vx + 20} 270 V250" stroke="{c(acc, 0.85)}" stroke-width="2"/>')
    return "\n".join(out)


def m_furnace(rng, pal):
    """炉火：炉膛与上升的热流线。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="250" y="330" width="300" height="150" rx="6" fill="{c(mid, 0.22)}" '
           f'stroke="{c(ink, 0.55)}" stroke-width="2"/>']
    out.append(f'<rect x="300" y="420" width="200" height="46" fill="{c(acc, 0.6)}"/>')
    for i in range(9):
        x = 320 + i * 20
        h = rng(70, 200)
        out.append(f'<path d="M{x} 410 C {x - 18} {410 - h * 0.6}, {x + 18} {410 - h * 0.8}, '
                   f'{x} {410 - h}" fill="none" stroke="{c(acc, 0.30 + 0.05 * (i % 4))}" '
                   f'stroke-width="3"/>')
    return "\n".join(out)


def m_lamp(rng, pal):
    """灯柱：一排路灯投下光锥。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<rect x="0" y="470" width="760" height="150" fill="{c(mid, 0.14)}"/>']
    for i in range(6):
        x = 90 + i * 120
        out.append(f'<path d="M{x} 470 V170" stroke="{c(ink, 0.6)}" stroke-width="4"/>')
        out.append(f'<path d="M{x - 26} 170 H{x + 26} L{x + 40} 194 H{x - 40} Z" '
                   f'fill="{c(acc, 0.62)}"/>')
        out.append(f'<path d="M{x - 40} 194 L{x - 92} 470 H{x + 92} L{x + 40} 194 Z" '
                   f'fill="{c(acc, 0.10)}"/>')
    return "\n".join(out)


def m_watchdrum(rng, pal):
    """更鼓：鼓面与鼓槌，声波扩散。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = []
    cx, cy = 380, 300
    for r in range(60, 220, 40):
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" '
                   f'stroke="{c(acc, 0.22)}" stroke-width="2"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="52" fill="{c(mid, 0.30)}" '
               f'stroke="{c(ink, 0.6)}" stroke-width="2"/>')
    for i in range(8):
        a = 2 * math.pi * i / 8
        out.append(f'<circle cx="{cx + 44 * math.cos(a):.1f}" cy="{cy + 44 * math.sin(a):.1f}" '
                   f'r="3.4" fill="{c(acc, 0.75)}"/>')
    out.append(f'<path d="M250 170 L360 270" stroke="{c(ink, 0.6)}" stroke-width="6"/>')
    return "\n".join(out)


def m_taillight(rng, pal):
    """尾灯：夜路上延伸的红光带与车影。"""
    ink, mid, acc = pal["ink"], pal["mid"], pal["accent"]
    out = [f'<path d="M60 470 L300 250 H700" fill="none" stroke="{c(mid, 0.3)}" stroke-width="120"/>']
    for i in range(6):
        y = 440 - i * 34
        x = 120 + i * 95
        out.append(f'<rect x="{x}" y="{y}" width="46" height="26" rx="4" '
                   f'fill="{c(mid, 0.34)}" stroke="{c(ink, 0.4)}" stroke-width="1"/>')
        out.append(f'<circle cx="{x + 40}" cy="{y + 13}" r="5" fill="{c(acc, 0.85)}"/>')
        out.append(f'<path d="M{x + 45} {y + 13} H{x + 45 + rng(40, 110)}" '
                   f'stroke="{c(acc, 0.28)}" stroke-width="3"/>')
    return "\n".join(out)


NEW_MOTIFS = {
    "screen": m_screen,
    "nodes": m_nodes,
    "fiber": m_fiber,
    "seal": m_seal,
    "gearline": m_gearline,
    "ruler": m_ruler,
    "furnace": m_furnace,
    "lamp": m_lamp,
    "watchdrum": m_watchdrum,
    "taillight": m_taillight,
}

MOTIFS = {**p2.MOTIFS, **NEW_MOTIFS}


def render_plate(no: int, title: str, line: str, motif: str, seed: int, pal: dict) -> str:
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
