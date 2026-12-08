"""《临界之外》· 夜行十部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《算法不渡》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《临界之外》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。

章稿体例：一章一文件（b05cMM.py，各导出 CHAPTER），按文件序自动装配。
`PLANNED_CHAPTERS` 是硬闸：章稿不齐一律拒绝渲染——半成品不入库。
一章一诗一图，诗图编号即指纹，一册之内零同图（多母题 × 不同 seed）。
"""

from __future__ import annotations

from importlib import import_module
from pathlib import Path

PLANNED_CHAPTERS = 50
PLANNED_HAN = 150_000


def _load_chapters() -> list[dict]:
    pkg = __package__
    files = sorted(Path(__file__).resolve().parent.glob("b05c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《临界之外》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《临界之外》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 5,
    "id": "book20261204_07",
    "source_title": "算法不渡",
    "title": "临界之外",
    "series": "夜行十部",
    "ordinal": 82,
    "subtitle_en": "Beyond the Threshold: When the Optimal Answer Turns",
    "subtitle_cn": "当最优解开始吃人",
    "position": "算法伦理 · 效率边界 · 人的余量",
    "genre": "协叙文（CoNarrative）· 风部",
    "edition": "夜行十部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "最优之外  ·  有人  ·  有余量",
    "symbol": "筏",
    "palette": {
        'bg1': [22, 18, 20],
        'bg2': [48, 38, 40],
        'primary': [204, 164, 140],
        'accent': [200, 96, 74],
        'text': [244, 236, 232],
        'paper': [244, 238, 234],
        'ink': [42, 32, 30],
        'mid': [140, 124, 118],
        'seal': '筏',
    },
    "motif": "ruler",
    "volumes": [
        ('01-卷一_最优', '卷一 · 最优'),
        ('02-卷二_越界', '卷二 · 越界'),
        ('03-卷三_余量', '卷三 · 余量'),
        ('04-卷四_人的账', '卷四 · 人的账'),
        ('05-卷五_止损', '卷五 · 止损'),
        ('06-卷六_之外', '卷六 · 之外'),
    ],
    "front": {
        "opening": [
            '系统给出的答案无一出错，只是照着它做，人会越来越少。他要想清楚：一个全对的系统，为什么让人越来越难受。',
        ],
        "preface": [
            '效率不是唯一的刻度。写这本书，是写一条线——线这边是最优，线那边是人。',
        ],
        "preface_title": '全对的答案，未必是好的答案',
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
