"""《一麦千丝》· 风物二部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-09 明示的题名刻度《中宁蒿子面》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《一麦千丝》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。
"""
from __future__ import annotations
from importlib import import_module
from pathlib import Path
PLANNED_CHAPTERS = 50
PLANNED_HAN = 150_000

def _load_chapters() -> list[dict]:
    pkg = __package__
    files = sorted(Path(__file__).resolve().parent.glob("b01c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《一麦千丝》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《一麦千丝》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters

BOOK = {
    "seq": 1,
    "id": "book20261209_04",
    "source_title": "中宁蒿子面",
    "title": "一麦千丝",
    "series": "风物二部",
    "ordinal": 93,
    "subtitle_en": "A Thousand Threads from One Wheat",
    "subtitle_cn": "一碗面里，藏着一整条山的来路",
    "position": "西北面食 · 手艺传承 · 当代产业纪实",
    "genre": "协叙文（CoNarrative）· 道部",
    "edition": "风物二部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "一麦千丝  ·  手上有准  ·  来路可查",
    "symbol": "丝",
    "palette": {
        'bg1': [18, 22, 20], 'bg2': [42, 50, 36], 'primary': [196, 164, 96],
        'accent': [176, 92, 58], 'text': [240, 236, 222], 'paper': [244, 240, 228],
        'ink': [32, 38, 28], 'mid': [120, 130, 104], 'seal': '丝',
    },
    "motif": "wheat",
    "volumes": [('01-卷一_麦地', '卷一 · 麦地'), ('02-卷二_磨坊', '卷二 · 磨坊'), ('03-卷三_案板', '卷三 · 案板'), ('04-卷四_灶台', '卷四 · 灶台'), ('05-卷五_铺面', '卷五 · 铺面'), ('06-卷六_归途', '卷六 · 归途')],
    "front": {
        "opening": ["这部书起念于一个很轻的动作：一把新麦从指缝里漏下去，落在磨盘上，声音细得几乎听不见。塬上的人却凭这一声，知道今年能不能磨出好粉。"],
        "preface": ["手艺最怕的不是失传，是被写成了配方。配方能印在纸上，手上的分寸印不上去。于是这部书不写配方，只写那些把分寸交出去的人。"],
        "preface_title": "手上的分寸，纸印不上去",
    },
    "chapters": [],
}
BOOK["chapters"] = _load_chapters()
