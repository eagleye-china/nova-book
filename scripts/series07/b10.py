"""《终线未明》· 夜行十部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《最后一条产线》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《终线未明》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。

章稿体例：一章一文件（b10cMM.py，各导出 CHAPTER），按文件序自动装配。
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
    files = sorted(Path(__file__).resolve().parent.glob("b10c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《终线未明》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《终线未明》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 10,
    "id": "book20261204_12",
    "source_title": "最后一条产线",
    "title": "终线未明",
    "series": "夜行十部",
    "ordinal": 87,
    "subtitle_en": "The Final Line Undimmed: The Last Good Batch",
    "subtitle_cn": "关厂之前，把最后一批做好",
    "position": "产业变迁 · 最后一批 · 体面收场",
    "genre": "协叙文（CoNarrative）· 道部",
    "edition": "夜行十部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "终线未明  ·  最后一批  ·  做得干净",
    "symbol": "末",
    "palette": {
        'bg1': [22, 20, 18],
        'bg2': [48, 44, 38],
        'primary': [198, 182, 150],
        'accent': [188, 96, 72],
        'text': [242, 238, 230],
        'paper': [242, 238, 230],
        'ink': [38, 34, 28],
        'mid': [136, 128, 112],
        'seal': '末',
    },
    "motif": "watchdrum",
    "volumes": [
        ('01-卷一_通知', '卷一 · 通知'),
        ('02-卷二_盘点', '卷二 · 盘点'),
        ('03-卷三_最后', '卷三 · 最后'),
        ('04-卷四_对手', '卷四 · 对手'),
        ('05-卷五_交账', '卷五 · 交账'),
        ('06-卷六_未明', '卷六 · 未明'),
    ],
    "front": {
        "opening": [
            '关厂通知贴出来那天，没人说话。工人们照常换了工装，照常开机——他们要把最后一批做得漂漂亮亮。',
        ],
        "preface": [
            '结束也是一件要好好做的事。写这本书，是写一群人怎样把最后一批活，做成自己的体面。',
        ],
        "preface_title": '最后一批，也要对得起手',
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
