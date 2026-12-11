#!/usr/bin/env python3
"""《小诺读易经》图版生成器 · 十二幅确定性矢量插画（第 95 部 · T95）。

产物：<nova-book>/images/2026/12/10/yijing-NN.svg（NN=01..12），每章一图。

设计口径（对齐《著书宪法》§5.3/§5.4 与《书体》§3.4）：
  · 纯 SVG、零外部素材、零随机数、零网络；纸纹 feTurbulence 固定 seed=31。
  · 画布 900 × 620，四周安全边 ≥32px；只用 rgba/十六进制确定性色值。
  · 一部一色系：玄（#0a1a26 / #163646）· 赭金（#d6ae60）· 青碧（#469ca8）
    · 素（#f0ecde），与封面 palette 同源，区别于《庄子》墨/纸/朱砂三族。
  · 右下角单字朱印「爻」（56px 边长），与封面、书脊同字；左侧竖排章题 ≤28px。
  · 一册之内十二幅母题零重复；图注 ≤28 汉字，只写画面里确实有的东西。

CAPTIONS 是图注唯一事实源，由 yijing_data.py 逐章引用，gen_yijing.py
断言「章节图注 == 图版 caption」且 ≤28 汉字，杜绝图注与画面脱钩。

章节 md 以 ../../../../../../images/2026/12/10/yijing-NN.svg 引用；
合订本由 build.py 自动改写为 ../../../../images/；MkDocs 由 docs/hooks.py
把仓库根 images/ 注入站点。
"""

from __future__ import annotations

import re
from pathlib import Path

import book_paths as bp

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = bp.image_dir(ROOT, "yijing-01.svg").parent

W, H = 900, 620
SEAL = "爻"

# 图注唯一事实源：编号 → ≤28 汉字，只写画面里真有的东西。
CAPTIONS: dict[int, str] = {
    1: "一道横线分开玄底与素底，上下各一枚圆点。",
    2: "三道横线自上而下叠起，左缘三枚圆点。",
    3: "低处一道短横，上方两道细弧，右上一枚圆点。",
    4: "顶端一道横线旁，一枚圆点正沿弧线回落。",
    5: "六道横线中第二道断开，断口露出玄色底色。",
    6: "一道斜线穿过六横，末端落一枚赭金实心点。",
    7: "五道横线居中一道加粗，两侧各留一处空位。",
    8: "一条细线自左下起，末端结一枚六角霜点。",
    9: "两组三横遥遥相对，中间一道虚线相连。",
    10: "六道横线分三层，层间各有一道细连线。",
    11: "一圈首尾相衔的双线，接口处留一道缺口。",
    12: "一横一竖交于中心，四角各一枚小圆点。",
}

# 每幅：(题名, 章号, 主体 SVG 片段)。主体坐标系 900x620。
PLATES: list[tuple[str, int, str]] = [
    (
        "一画分界 · 两仪初分",
        1,
        """
        <rect x="0" y="0" width="900" height="306" fill="#0a1a26" opacity=".92"/>
        <rect x="0" y="314" width="900" height="306" fill="#f0ecde" opacity=".96"/>
        <rect x="0" y="306" width="900" height="8" fill="#d6ae60"/>
        <circle cx="450" cy="150" r="40" fill="#f0ecde" opacity=".9"/>
        <circle cx="450" cy="470" r="40" fill="#0a1a26" opacity=".82"/>
        <path d="M120 150 H330 M570 150 H780" stroke="#d6ae60" stroke-width="2" opacity=".55"/>
        <path d="M120 470 H330 M570 470 H780" stroke="#469ca8" stroke-width="2" opacity=".55"/>
        """,
    ),
    (
        "三位立序 · 三爻成列",
        2,
        """
        <g stroke="#f0ecde" stroke-width="16" stroke-linecap="square" opacity=".92">
          <path d="M210 170 H690"/>
          <path d="M210 300 H690"/>
          <path d="M210 430 H690"/>
        </g>
        <g stroke="#d6ae60" stroke-width="2" fill="none" opacity=".7">
          <path d="M160 120 V480"/>
          <circle cx="160" cy="170" r="7" fill="#d6ae60"/>
          <circle cx="160" cy="300" r="7" fill="#d6ae60"/>
          <circle cx="160" cy="430" r="7" fill="#d6ae60"/>
        </g>
        <text x="180" y="140" font-family="serif" font-size="18" fill="#d6ae60">上</text>
        <text x="180" y="270" font-family="serif" font-size="18" fill="#d6ae60">中</text>
        <text x="180" y="400" font-family="serif" font-size="18" fill="#d6ae60">下</text>
        """,
    ),
    (
        "潜而有待 · 初九勿用",
        3,
        """
        <rect x="0" y="0" width="900" height="620" fill="#0a1a26" opacity=".22"/>
        <path d="M180 470 H420" stroke="#f0ecde" stroke-width="18" stroke-linecap="square"/>
        <path d="M180 472 H420" stroke="#d6ae60" stroke-width="2" opacity=".6"/>
        <g stroke="#469ca8" stroke-width="1.6" fill="none" opacity=".45">
          <path d="M120 300 Q260 250 400 296"/>
          <path d="M180 230 Q320 190 460 232"/>
        </g>
        <circle cx="700" cy="180" r="26" fill="#d6ae60" opacity=".9"/>
        <circle cx="700" cy="180" r="44" fill="none" stroke="#d6ae60" stroke-width="1.4" opacity=".45"/>
        """,
    ),
    (
        "极处知回 · 亢龙有悔",
        4,
        """
        <path d="M120 150 H780" stroke="#f0ecde" stroke-width="18" stroke-linecap="square"/>
        <path d="M690 150 Q640 260 520 340 Q420 404 300 430"
              stroke="#d6ae60" stroke-width="3" fill="none" opacity=".85"/>
        <circle cx="300" cy="430" r="15" fill="#a83430"/>
        <circle cx="690" cy="150" r="10" fill="#f0ecde"/>
        <g stroke="#469ca8" stroke-width="1.5" fill="none" opacity=".5">
          <path d="M120 500 H780"/>
          <path d="M120 530 H620"/>
        </g>
        """,
    ),
    (
        "变者有权 · 二爻断开",
        5,
        """
        <g stroke="#f0ecde" stroke-width="15" stroke-linecap="square">
          <path d="M200 120 H700"/>
          <path d="M200 190 H420"/>
          <path d="M480 190 H700" stroke="#d6ae60"/>
          <path d="M200 260 H700"/>
          <path d="M200 330 H700"/>
          <path d="M200 400 H700"/>
          <path d="M200 470 H700"/>
        </g>
        <rect x="420" y="176" width="60" height="28" fill="#0a1a26"/>
        <path d="M420 176 V204 M480 176 V204" stroke="#a83430" stroke-width="2"/>
        """,
    ),
    (
        "动必留痕 · 斜线穿六",
        6,
        """
        <g stroke="#f0ecde" stroke-width="13" stroke-linecap="square" opacity=".85">
          <path d="M220 130 H680"/>
          <path d="M220 200 H680"/>
          <path d="M220 270 H680"/>
          <path d="M220 340 H680"/>
          <path d="M220 410 H680"/>
          <path d="M220 480 H680"/>
        </g>
        <path d="M150 540 L760 96" stroke="#d6ae60" stroke-width="4" fill="none"/>
        <circle cx="760" cy="96" r="17" fill="#d6ae60"/>
        <circle cx="760" cy="96" r="30" fill="none" stroke="#d6ae60" stroke-width="1.6" opacity=".5"/>
        """,
    ),
    (
        "中不为均 · 三爻加粗",
        7,
        """
        <g stroke="#f0ecde" stroke-width="10" stroke-linecap="square" opacity=".8">
          <path d="M240 140 H660"/>
          <path d="M240 220 H660"/>
        </g>
        <path d="M200 300 H700" stroke="#d6ae60" stroke-width="24" stroke-linecap="square"/>
        <g stroke="#f0ecde" stroke-width="10" stroke-linecap="square" opacity=".8">
          <path d="M240 380 H660"/>
          <path d="M240 460 H660"/>
        </g>
        <rect x="120" y="286" width="48" height="28" fill="none" stroke="#469ca8" stroke-width="2"/>
        <rect x="732" y="286" width="48" height="28" fill="none" stroke="#469ca8" stroke-width="2"/>
        """,
    ),
    (
        "霜先于冰 · 细线结霜",
        8,
        """
        <path d="M100 520 Q260 470 380 486 T620 400 T800 300"
              stroke="#469ca8" stroke-width="2.4" fill="none" opacity=".8"/>
        <g stroke="#f0ecde" stroke-width="1.6" fill="none" opacity=".55">
          <path d="M180 500 l14 -8 M260 480 l14 -8 M340 478 l14 -8"/>
          <path d="M500 430 l14 -8 M580 408 l14 -8 M660 372 l14 -8"/>
        </g>
        <g transform="translate(800 300)" stroke="#d6ae60" stroke-width="2" fill="none">
          <path d="M0 -22 V22 M-19 -11 L19 11 M-19 11 L19 -11"/>
          <circle cx="0" cy="0" r="8" fill="#f0ecde"/>
        </g>
        """,
    ),
    (
        "声气自应 · 两组三横",
        9,
        """
        <g stroke="#f0ecde" stroke-width="14" stroke-linecap="square">
          <path d="M120 180 H340"/>
          <path d="M120 270 H340"/>
          <path d="M120 360 H340"/>
          <path d="M560 180 H780"/>
          <path d="M560 270 H780"/>
          <path d="M560 360 H780"/>
        </g>
        <path d="M340 270 H560" stroke="#d6ae60" stroke-width="3"
              stroke-dasharray="12 10" fill="none"/>
        <circle cx="340" cy="270" r="8" fill="#d6ae60"/>
        <circle cx="560" cy="270" r="8" fill="#d6ae60"/>
        """,
    ),
    (
        "六位相与 · 三层连线",
        10,
        """
        <g stroke="#f0ecde" stroke-width="12" stroke-linecap="square">
          <path d="M230 150 H670"/>
          <path d="M230 200 H670"/>
          <path d="M230 290 H670"/>
          <path d="M230 340 H670"/>
          <path d="M230 430 H670"/>
          <path d="M230 480 H670"/>
        </g>
        <g stroke="#469ca8" stroke-width="2" fill="none" opacity=".75">
          <path d="M170 175 V200 M170 315 V340 M170 455 V480"/>
          <path d="M730 175 V200 M730 315 V340 M730 455 V480"/>
        </g>
        <path d="M170 200 H730 M170 340 H730 M170 480 H730"
              stroke="#d6ae60" stroke-width="1.2" opacity=".4"/>
        """,
    ),
    (
        "终即是始 · 衔环留缺",
        11,
        """
        <circle cx="450" cy="310" r="180" fill="none" stroke="#f0ecde" stroke-width="16"
                stroke-dasharray="980 152" transform="rotate(-96 450 310)" opacity=".9"/>
        <circle cx="450" cy="310" r="150" fill="none" stroke="#d6ae60" stroke-width="3"
                stroke-dasharray="820 122" transform="rotate(-96 450 310)" opacity=".8"/>
        <circle cx="450" cy="310" r="52" fill="#469ca8" opacity=".22"/>
        """,
    ),
    (
        "如实为健 · 横竖交心",
        12,
        """
        <path d="M120 310 H780" stroke="#f0ecde" stroke-width="14" stroke-linecap="square"/>
        <path d="M450 80 V540" stroke="#d6ae60" stroke-width="14" stroke-linecap="square"/>
        <circle cx="450" cy="310" r="30" fill="#469ca8"/>
        <g fill="#f0ecde" opacity=".85">
          <circle cx="150" cy="110" r="9"/>
          <circle cx="750" cy="110" r="9"/>
          <circle cx="150" cy="510" r="9"/>
          <circle cx="750" cy="510" r="9"/>
        </g>
        """,
    ),
]


def _defs() -> str:
    """确定性 defs：渐变 + 固定 seed 纸纹，零随机数，重跑字节一致。"""
    return """
    <defs>
      <linearGradient id="paper" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#12283a"/>
        <stop offset=".55" stop-color="#1c4054"/>
        <stop offset="1" stop-color="#0a1a26"/>
      </linearGradient>
      <radialGradient id="halo">
        <stop offset="0" stop-color="#f0ecde" stop-opacity=".22"/>
        <stop offset="1" stop-color="#469ca8" stop-opacity="0"/>
      </radialGradient>
      <filter id="grain" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="3" seed="31" result="n"/>
        <feColorMatrix in="n" type="saturate" values="0" result="g"/>
        <feComponentTransfer in="g" result="a"><feFuncA type="linear" slope="0.05"/></feComponentTransfer>
        <feBlend in="SourceGraphic" in2="a" mode="multiply"/>
      </filter>
    </defs>
    """


def _vertical_title(title: str) -> str:
    """左侧竖排章题：取前四字、字号 24px（≤28px），全落在上半玄底内，
    不跨分界主体、不压主视觉（书体 §3.4 与 §7 第 6 条）。"""
    chars = [c for c in title if c not in " ·:："][:4]
    rows = "\n".join(
        f'<text x="56" y="{150 + i * 34}" font-family="serif" font-size="24" '
        f'fill="#d6ae60" opacity=".82">{c}</text>'
        for i, c in enumerate(chars)
    )
    return f"    <g>\n{rows}\n    </g>\n"


def render_plate(no: int, title: str, body: str) -> str:
    """渲染单幅图版：底纹 + 主体 + 竖排章题 + 安全边框 + 单字朱印 + 落款。"""
    seal = f"""
    <g transform="translate(796 504)">
      <rect x="0" y="0" width="56" height="56" rx="4" fill="#a83430"/>
      <rect x="5" y="5" width="46" height="46" rx="2" fill="none" stroke="#f0ecde" stroke-width="1.6"/>
      <text x="28" y="39" text-anchor="middle" font-family="serif" font-size="32" fill="#f0ecde">{SEAL}</text>
    </g>
    <text x="66" y="66" font-family="serif" font-size="21" fill="#f0ecde" opacity=".9">{title}</text>
    <text x="66" y="92" font-family="serif" font-size="13" fill="#d6ae60" opacity=".85">
      图版 {no:02d} / 十二 · 小诺（Nova）AI 出版社
    </text>
    <rect x="32" y="32" width="{W - 64}" height="{H - 64}" fill="none"
          stroke="#d6ae60" stroke-width="1" opacity=".38"/>
    """
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-label="{title}">\n'
        f"<title>{title}</title>\n"
        + _defs()
        + f'<rect width="{W}" height="{H}" fill="url(#paper)" filter="url(#grain)"/>\n'
        + '<circle cx="450" cy="310" r="300" fill="url(#halo)"/>\n'
        + body.strip()
        + "\n"
        + _vertical_title(title)
        + seal
        + "</svg>\n"
    )


def write_plates() -> list[Path]:
    """写出十二幅图版；编号连续性由调用方 gen_yijing.py 再断言一次。"""
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    out: list[Path] = []
    for idx, (title, no, body) in enumerate(PLATES, start=1):
        if no != idx:
            raise RuntimeError(f"图版编号不连续：{no} != {idx}")
        path = IMG_DIR / f"yijing-{idx:02d}.svg"
        path.write_text(render_plate(idx, title, body), encoding="utf-8")
        out.append(path)
    return out


def validate() -> None:
    """图注契约：编号齐备、≤28 汉字、一册零同图（母题片段两两不同）。"""
    han = re.compile(r"[一-龥]")
    assert set(CAPTIONS) == set(range(1, 13)), "图注编号不齐"
    assert [no for _t, no, _b in PLATES] == list(range(1, 13)), "图版编号不齐"
    for no, cap in CAPTIONS.items():
        assert len(han.findall(cap)) <= 28, f"图注 {no} 超 28 汉字：{cap}"
    bodies = [b.strip() for _t, _n, b in PLATES]
    assert len(set(bodies)) == 12, "一册之内出现同图母题"
    assert len(set(CAPTIONS.values())) == 12, "图注跨章复用"


if __name__ == "__main__":
    validate()
    paths = write_plates()
    print(f"✅ 生成 {len(paths)} 幅《小诺读易经》图版 → {IMG_DIR.as_posix()}")
