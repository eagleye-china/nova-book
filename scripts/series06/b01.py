"""《十进制计算机》· 数之器书系（单部）· 当代技术叙事 · 六卷十二章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《十进制计算机》与体量刻度，
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。
按 CSA 明示，成品书名沿用《十进制计算机》，原题同时入 source_title 留痕。

章稿体例：一章一文件（b01cMM.py，各导出 CHAPTER），按文件序自动装配。
`PLANNED_CHAPTERS` 是硬闸：章稿不齐一律拒绝渲染——半成品不入库。
一章一诗一图，诗图编号即指纹，一册之内零同图（六种母题 × 不同 seed）。
"""

from __future__ import annotations

from importlib import import_module
from pathlib import Path

PLANNED_CHAPTERS = 12
PLANNED_HAN = 20_000


def _load_chapters() -> list[dict]:
    pkg = __package__
    files = sorted(Path(__file__).resolve().parent.glob("b01c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《十进制计算机》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《十进制计算机》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 1,
    "id": "book20261204_01",
    "source_title": "十进制计算机",
    "ordinal": 78,
    "title": "十进制计算机",
    "subtitle_en": "The Decimal Machine: Rods, Gears, and the Art of Counting by Ten",
    "subtitle_cn": "十进之器：算筹、齿轮与进位",
    "position": "计算技术 · 数制史 · 当代工程叙事",
    "genre": "协叙文（CoNarrative）· 道部",
    "edition": "数之器书系版 v1.0.0",
    "scale_ref": "题名刻度约 2 万字 → 六卷十二章",
    "tagline": "数位有界  ·  进位有声  ·  十而复始",
    "symbol": "ten",
    "palette": {
        "bg1": [16, 24, 22],
        "bg2": [34, 48, 42],
        "primary": [206, 168, 96],
        "accent": [178, 96, 52],
        "text": [238, 232, 214],
        "paper": [240, 234, 216],
        "ink": [30, 40, 36],
        "mid": [126, 138, 118],
        "seal": "十",
    },
    "motif": "rods",
    "volumes": [
        ("01-卷一_筹", "卷一 · 筹"),
        ("02-卷二_齿", "卷二 · 齿"),
        ("03-卷三_位", "卷三 · 位"),
        ("04-卷四_进", "卷四 · 进"),
        ("05-卷五_器", "卷五 · 器"),
        ("06-卷六_归", "卷六 · 归"),
    ],
    "front": {
        "opening": [
            "这部书起念于一个很轻的问题：机器为什么偏要数到十？人长着十根手指，这件事几乎所有人都知道；"
            "可一台由铜、铁、线与硅做成的机器，为什么也要照着十根手指的样子去数，却不是人人说得清。",
            "我们把这个问题放进一座真实的当代城市、一间做精密计量仪器的公司、一群每天和砝码与读数打交道的人手里。"
            "故事是虚构的，数制、器物与工程逻辑是可核对的。 ── 著者",
        ],
        "preface": [
            "协叙文写当代事，也写器物里的人。十进制不是古董，它活在很多不能出错的地方：账本、票据、计量、薪酬、"
            "每一个必须算准到分的角落。写它，是写一种不肯将就的准确。",
        ],
        "preface_title": "数十的人，与不肯出错的机器",
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
