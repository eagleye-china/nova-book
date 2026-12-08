"""《初器无声》· 夜行十部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《零号产线》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《初器无声》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。

章稿体例：一章一文件（b06cMM.py，各导出 CHAPTER），按文件序自动装配。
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
    files = sorted(Path(__file__).resolve().parent.glob("b06c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《初器无声》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《初器无声》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 6,
    "id": "book20261204_08",
    "source_title": "零号产线",
    "title": "初器无声",
    "series": "夜行十部",
    "ordinal": 83,
    "subtitle_en": "The Silent First Machine: Those Without Names on Line Zero",
    "subtitle_cn": "第一条产线上，没有名字的人",
    "position": "智能制造 · 产线调试 · 无名者的力气",
    "genre": "协叙文（CoNarrative）· 道部",
    "edition": "夜行十部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "第一条线  ·  无声  ·  托底的人",
    "symbol": "枢",
    "palette": {
        'bg1': [20, 20, 16],
        'bg2': [44, 44, 32],
        'primary': [196, 176, 110],
        'accent': [196, 110, 60],
        'text': [240, 238, 228],
        'paper': [240, 238, 226],
        'ink': [38, 38, 28],
        'mid': [132, 130, 108],
        'seal': '枢',
    },
    "motif": "gearline",
    "volumes": [
        ('01-卷一_试机', '卷一 · 试机'),
        ('02-卷二_磨合', '卷二 · 磨合'),
        ('03-卷三_瑕疵', '卷三 · 瑕疵'),
        ('04-卷四_守线', '卷四 · 守线'),
        ('05-卷五_换人', '卷五 · 换人'),
        ('06-卷六_成器', '卷六 · 成器'),
    ],
    "front": {
        "opening": [
            '零号产线是厂里最旧的一条，也是唯一没出过批次事故的一条。守它的人没什么头衔，只有一个习惯：每次开机前，先用手摸一遍夹具。',
        ],
        "preface": [
            '机器不会记住人，产线会。写这本书，是写在最优算法之外，那些靠手感托住质量的人。',
        ],
        "preface_title": '第一条线上，力气也有名字',
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
