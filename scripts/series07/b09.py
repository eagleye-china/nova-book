"""《末线无声》· 夜行十部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《城市守夜人》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《末线无声》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。

章稿体例：一章一文件（b09cMM.py，各导出 CHAPTER），按文件序自动装配。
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
    files = sorted(Path(__file__).resolve().parent.glob("b09c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《末线无声》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《末线无声》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 9,
    "id": "book20261204_11",
    "source_title": "城市守夜人",
    "title": "末线无声",
    "series": "夜行十部",
    "ordinal": 86,
    "subtitle_en": "The Last Line Is Silent: Those Who Never Sleep",
    "subtitle_cn": "末班车上，那些不睡觉的人",
    "position": "城市守护 · 夜班岗位 · 平常人的担当",
    "genre": "协叙文（CoNarrative）· 道部",
    "edition": "夜行十部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "末线无声  ·  有人醒着  ·  城才睡得着",
    "symbol": "更",
    "palette": {
        'bg1': [14, 18, 24],
        'bg2': [32, 40, 52],
        'primary': [150, 172, 206],
        'accent': [212, 116, 80],
        'text': [236, 238, 244],
        'paper': [238, 240, 244],
        'ink': [24, 30, 40],
        'mid': [116, 126, 140],
        'seal': '更',
    },
    "motif": "lamp",
    "volumes": [
        ('01-卷一_末班', '卷一 · 末班'),
        ('02-卷二_夜巡', '卷二 · 夜巡'),
        ('03-卷三_空站', '卷三 · 空站'),
        ('04-卷四_寻常', '卷四 · 寻常'),
        ('05-卷五_小事', '卷五 · 小事'),
        ('06-卷六_天亮', '卷六 · 天亮'),
    ],
    "front": {
        "opening": [
            '城市睡着以后，还有一条线在跑。车上没有几个人，每个人都不说话。他们守着一座城市最安静的几个小时。',
        ],
        "preface": [
            '守护不总是惊天动地，很多时候只是末班车上多看的那一眼。写这本书，是写那些不上新闻的夜。',
        ],
        "preface_title": '有人醒着，城市才敢睡',
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
