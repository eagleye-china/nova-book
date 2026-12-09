"""《掌上有准》· 风物二部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-09 明示的题名刻度《手抓羊肉》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《掌上有准》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。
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
        raise SystemExit("[FAIL] 《掌上有准》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《掌上有准》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters

BOOK = {
    "seq": 2,
    "id": "book20261209_05",
    "source_title": "手抓羊肉",
    "title": "掌上有准",
    "series": "风物二部",
    "ordinal": 94,
    "subtitle_en": "A Sure Hand Over the Fire",
    "subtitle_cn": "火候不等人，人也不等火候",
    "position": "西北肉食 · 火候手艺 · 当代产业纪实",
    "genre": "协叙文（CoNarrative）· 道部",
    "edition": "风物二部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "掌上有准  ·  火不虚烧  ·  席上有人",
    "symbol": "炙",
    "palette": {
        'bg1': [24, 16, 14], 'bg2': [52, 28, 22], 'primary': [206, 132, 74],
        'accent': [184, 72, 48], 'text': [244, 234, 222], 'paper': [246, 236, 222],
        'ink': [40, 24, 20], 'mid': [134, 96, 78], 'seal': '炙',
    },
    "motif": "ember",
    "volumes": [('01-卷一_圈舍', '卷一 · 圈舍'), ('02-卷二_选肉', '卷二 · 选肉'), ('03-卷三_井水', '卷三 · 井水'), ('04-卷四_灶火', '卷四 · 灶火'), ('05-卷五_远席', '卷五 · 远席'), ('06-卷六_传手', '卷六 · 传手')],
    "front": {
        "opening": ["坡南的灶台没有刻度。火多大、水几滚、什么时候起锅，全在掌勺人腕子上的一瞬。有人拿表去量，量出来的数字都对，出锅的味道却差了一截。"],
        "preface": ["能写下来的叫标准，写不下来的叫准头。标准可以印成册子发到每一间厨房，准头只能一只手交给另一只手。这部书写的是交接那一下。"],
        "preface_title": "准头只能一只手交给另一只手",
    },
    "chapters": [],
}
BOOK["chapters"] = _load_chapters()
