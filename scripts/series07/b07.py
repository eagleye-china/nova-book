"""《尺上有度》· 夜行十部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《标准之上》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《尺上有度》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。

章稿体例：一章一文件（b07cMM.py，各导出 CHAPTER），按文件序自动装配。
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
    files = sorted(Path(__file__).resolve().parent.glob("b07c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《尺上有度》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《尺上有度》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 7,
    "id": "book20261204_09",
    "source_title": "标准之上",
    "title": "尺上有度",
    "series": "夜行十部",
    "ordinal": 84,
    "subtitle_en": "Above the Standard: The Extra Measure Beyond the Rule",
    "subtitle_cn": "比标准多出来的那一点",
    "position": "标准工程 · 质量刻度 · 经验的分寸",
    "genre": "协叙文（CoNarrative）· 道部",
    "edition": "夜行十部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "按尺而行  ·  不止于尺  ·  分寸在人",
    "symbol": "衡",
    "palette": {
        'bg1': [16, 22, 24],
        'bg2': [36, 48, 48],
        'primary': [124, 190, 172],
        'accent': [206, 150, 72],
        'text': [234, 240, 236],
        'paper': [238, 242, 238],
        'ink': [26, 38, 38],
        'mid': [112, 134, 128],
        'seal': '衡',
    },
    "motif": "ruler",
    "volumes": [
        ('01-卷一_达标', '卷一 · 达标'),
        ('02-卷二_多一分', '卷二 · 多一分'),
        ('03-卷三_边界', '卷三 · 边界'),
        ('04-卷四_争执', '卷四 · 争执'),
        ('05-卷五_定度', '卷五 · 定度'),
        ('06-卷六_之上', '卷六 · 之上'),
    ],
    "front": {
        "opening": [
            '检验员老周有一句口头禅：合格是底线，不是目标。年轻人嫌他较真，直到一批按底线做货的产品在客户那里出了事。',
        ],
        "preface": [
            '标准是写下来的分寸，标准之上是没写下来的分寸。写这本书，是写那多出来的一点。',
        ],
        "preface_title": '合格容易，合适很难',
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
