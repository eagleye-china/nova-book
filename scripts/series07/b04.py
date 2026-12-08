"""《黑箱独白》· 夜行十部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《暗流协议》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《黑箱独白》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。

章稿体例：一章一文件（b04cMM.py，各导出 CHAPTER），按文件序自动装配。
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
    files = sorted(Path(__file__).resolve().parent.glob("b04c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《黑箱独白》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《黑箱独白》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 4,
    "id": "book20261204_06",
    "source_title": "暗流协议",
    "title": "黑箱独白",
    "series": "夜行十部",
    "ordinal": 81,
    "subtitle_en": "Black Box Monologue: When the Algorithm Will Not Explain",
    "subtitle_cn": "算法不说理由，人替它说",
    "position": "算法可解释性 · 数据暗流 · 责任追问",
    "genre": "协叙文（CoNarrative）· 风部",
    "edition": "夜行十部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "黑箱无口  ·  人有追问  ·  账要有人认",
    "symbol": "箱",
    "palette": {
        'bg1': [16, 18, 26],
        'bg2': [34, 38, 54],
        'primary': [150, 160, 206],
        'accent': [206, 104, 92],
        'text': [236, 236, 244],
        'paper': [240, 240, 244],
        'ink': [28, 30, 44],
        'mid': [122, 124, 142],
        'seal': '箱',
    },
    "motif": "seal",
    "volumes": [
        ('01-卷一_结果', '卷一 · 结果'),
        ('02-卷二_不问', '卷二 · 不问'),
        ('03-卷三_暗账', '卷三 · 暗账'),
        ('04-卷四_追问', '卷四 · 追问'),
        ('05-卷五_开口', '卷五 · 开口'),
        ('06-卷六_认账', '卷六 · 认账'),
    ],
    "front": {
        "opening": [
            '一个决定被做出，没有人知道为什么。问系统，系统沉默；问人，人说这是系统定的。这本书从一个不肯接受沉默的人写起。',
        ],
        "preface": [
            '黑箱不是借口。写这本书，是写一群人怎样把一个说不清的决定，一步一步问到有人负责。',
        ],
        "preface_title": '说不清的决定，总要有人说清',
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
