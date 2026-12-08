"""《孤岛不信》· 夜行十部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《断网之刃》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《孤岛不信》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。

章稿体例：一章一文件（b02cMM.py，各导出 CHAPTER），按文件序自动装配。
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
    files = sorted(Path(__file__).resolve().parent.glob("b02c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《孤岛不信》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《孤岛不信》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 2,
    "id": "book20261204_04",
    "source_title": "断网之刃",
    "title": "孤岛不信",
    "series": "夜行十部",
    "ordinal": 79,
    "subtitle_en": "Island of Unbelief: When Every Link Goes Dark",
    "subtitle_cn": "当所有连接都断开，你还信谁",
    "position": "网络攻防 · 断网危机 · 信任重构",
    "genre": "协叙文（CoNarrative）· 风部",
    "edition": "夜行十部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "线断之后  ·  人还在  ·  信未绝",
    "symbol": "鞘",
    "palette": {
        'bg1': [18, 16, 24],
        'bg2': [40, 34, 52],
        'primary': [168, 150, 210],
        'accent': [220, 110, 90],
        'text': [238, 234, 242],
        'paper': [240, 236, 242],
        'ink': [34, 28, 44],
        'mid': [126, 116, 140],
        'seal': '鞘',
    },
    "motif": "nodes",
    "volumes": [
        ('01-卷一_断线', '卷一 · 断线'),
        ('02-卷二_孤岛', '卷二 · 孤岛'),
        ('03-卷三_暗桩', '卷三 · 暗桩'),
        ('04-卷四_试探', '卷四 · 试探'),
        ('05-卷五_归信', '卷五 · 归信'),
        ('06-卷六_重连', '卷六 · 重连'),
    ],
    "front": {
        "opening": [
            '断网那天，他以为最坏的是失去联系。后来才发现，最坏的是发现自己在断网之前，就已经信错了人。',
        ],
        "preface": [
            '连接随时会断，信任却要一点点重建。这本书写的不是技术，是断线之后人怎么重新站在一起。',
        ],
        "preface_title": '断了网，才看清谁在身边',
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
