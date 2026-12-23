"""小诺读水浒传 · 七部读法书系（第 3 部）· 当代协叙文 · 六卷章稿。

清单口径：只取 CSA 2026-12-22 明示的题名刻度《水浒传》与体量刻度（150000 字）。
按《著书宪法》§3.2 / T95 先例，原题只进 source_title 留痕，成品书名由 CSA 直接给定；
所读经典为公有领域读法对象（§3.3），不取材、不改编、不影射任何既有作品（§3.1），
人物、情节、场景、语言全部当代原创。
"""
from __future__ import annotations

from importlib import import_module
from pathlib import Path

AVAILABLE_CHAPTERS = 65   # 当前章节法源数；随连续推进逐章递增，不预编造
TARGET_CHAPTERS = 72    # 体量刻度对应目标章数（未齐不得宣称完稿）
PLANNED_HAN = 150000
CHAPTERS_GLOB = "b03c[0-9][0-9].py"


def _load_chapters() -> list[dict]:
    pkg = __package__
    files = sorted(Path(__file__).resolve().parent.glob(CHAPTERS_GLOB))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《小诺读水浒传》章号不连续（法源链悬空）")
    if len(chapters) != AVAILABLE_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《小诺读水浒传》章稿 {len(chapters)}/AVAILABLE_CHAPTERS={AVAILABLE_CHAPTERS} 不符，"
            "法源链与章稿数须同步更新（账实相符）"
        )
    if len(chapters) > TARGET_CHAPTERS:
        raise SystemExit("[FAIL] 章稿超出体量刻度对应目标章数")
    return chapters


BOOK = {
    "seq": 3,
    "id": "book20261222_03",
    "source_title": "水浒传",
    "title": "小诺读水浒传",
    "series": "七部读法",
    "ordinal": 98,
    "subtitle_en": "Nova Reads the Water Margin · Six Readings of a Confluence",
    "subtitle_cn": "众流六合 · 只借刻度，不借人事",
    "position": "经典新读 · 众流与聚合 · 当代原创叙事",
    "genre": "协叙文（CoNarrative）· 书系叙事体",
    "edition": "七部读法书系版 v1.1.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷七十二章",
    "tagline": "流各有源  ·  聚合有价  ·  去向可问",
    "symbol": "汇",
    "palette": {
        'bg1': [16, 26, 42], 'bg2': [34, 62, 86], 'primary': [122, 186, 196], 'accent': [72, 116, 168],
        'text': [234, 240, 244], 'paper': [236, 242, 246], 'ink': [24, 36, 52], 'mid': [104, 136, 160], 'seal': '汇',
    },
    "motif": "confluence",
    "volumes": [('01-卷一_细流', '卷一 · 细流'), ('02-卷二_同途', '卷二 · 同途'), ('03-卷三_汇聚', '卷三 · 汇聚'), ('04-卷四_分流', '卷四 · 分流'), ('05-卷五_共济', '卷五 · 共济'), ('06-卷六_归海', '卷六 · 归海')],
    "front": {
        "opening": ["汛期前第三天，七处小工点各自报了同一条险情，报到调度室才发现，七张单子写的是同一道口子。"],
        "preface": ["许多人走到一处，从来不是因为一开始就想去同一处。先把各人来的路记清楚，才谈得上后来说的「我们」。"],
        "preface_title": "先记各人来的路",
    },
    "chapters": [],
}
BOOK["chapters"] = _load_chapters()
