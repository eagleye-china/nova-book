"""《无声之器》· 夜行十部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《零信任孤客》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《无声之器》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。

章稿体例：一章一文件（b03cMM.py，各导出 CHAPTER），按文件序自动装配。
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
    files = sorted(Path(__file__).resolve().parent.glob("b03c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《无声之器》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《无声之器》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 3,
    "id": "book20261204_05",
    "source_title": "零信任孤客",
    "title": "无声之器",
    "series": "夜行十部",
    "ordinal": 80,
    "subtitle_en": "The Silent Instrument: A Measure That Trusts No One",
    "subtitle_cn": "一把不验证任何人的尺子",
    "position": "零信任架构 · 独行审计 · 技术伦理",
    "genre": "协叙文（CoNarrative）· 风部",
    "edition": "夜行十部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "不验证  ·  不轻信  ·  不肯放",
    "symbol": "客",
    "palette": {
        'bg1': [14, 22, 22],
        'bg2': [28, 46, 44],
        'primary': [130, 196, 170],
        'accent': [214, 140, 80],
        'text': [234, 240, 236],
        'paper': [238, 242, 238],
        'ink': [22, 38, 34],
        'mid': [112, 132, 124],
        'seal': '客',
    },
    "motif": "fiber",
    "volumes": [
        ('01-卷一_不认', '卷一 · 不认'),
        ('02-卷二_独行', '卷二 · 独行'),
        ('03-卷三_暗码', '卷三 · 暗码'),
        ('04-卷四_反证', '卷四 · 反证'),
        ('05-卷五_交心', '卷五 · 交心'),
        ('06-卷六_定尺', '卷六 · 定尺'),
    ],
    "front": {
        "opening": [
            '他有一把尺，不量长短，只量一句话能不能被证明。很多人不喜欢这把尺，因为它连熟人也不放过。',
        ],
        "preface": [
            '零信任不是谁都不信，是把每一次信任都变成可以核对的事。写这本书，是写一个人怎样把怀疑变成一种诚实。',
        ],
        "preface_title": '不肯轻信的人，往往最不肯骗人',
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
