"""《炉火不熄》· 夜行十部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《薪火智造》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《炉火不熄》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。

章稿体例：一章一文件（b08cMM.py，各导出 CHAPTER），按文件序自动装配。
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
    files = sorted(Path(__file__).resolve().parent.glob("b08c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《炉火不熄》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《炉火不熄》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 8,
    "id": "book20261204_10",
    "source_title": "薪火智造",
    "title": "炉火不熄",
    "series": "夜行十部",
    "ordinal": 85,
    "subtitle_en": "The Furnace Never Sleeps: Masters and Their Last Apprentice",
    "subtitle_cn": "老师傅和他们的最后一个徒弟",
    "position": "智造传承 · 匠人经验 · 两代人",
    "genre": "协叙文（CoNarrative）· 道部",
    "edition": "夜行十部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "炉火不熄  ·  手艺有继  ·  人不断",
    "symbol": "烛",
    "palette": {
        'bg1': [26, 18, 14],
        'bg2': [54, 38, 28],
        'primary': [224, 150, 86],
        'accent': [196, 72, 48],
        'text': [246, 238, 230],
        'paper': [244, 236, 226],
        'ink': [42, 30, 22],
        'mid': [148, 122, 104],
        'seal': '烛',
    },
    "motif": "furnace",
    "volumes": [
        ('01-卷一_接火', '卷一 · 接火'),
        ('02-卷二_学徒', '卷二 · 学徒'),
        ('03-卷三_守炉', '卷三 · 守炉'),
        ('04-卷四_改法', '卷四 · 改法'),
        ('05-卷五_交班', '卷五 · 交班'),
        ('06-卷六_不熄', '卷六 · 不熄'),
    ],
    "front": {
        "opening": [
            '车间要上自动化，老师傅没反对，只提了一个条件：让年轻人先学会用手判断，再交给机器。有人笑他守旧，他知道自己在留什么。',
        ],
        "preface": [
            '机器可以替代动作，替代不了判断。写这本书，是写一门手艺怎样从一个手传到另一个手。',
        ],
        "preface_title": '传下去的，不只是技术',
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
