"""小诺读三十六计 · 七部读法书系（第 7 部）· 当代协叙文 · 六卷章稿。

清单口径：只取 CSA 2026-12-22 明示的题名刻度《三十六计》与体量刻度（100000 字）。
按《著书宪法》§3.2 / T95 先例，原题只进 source_title 留痕，成品书名由 CSA 直接给定；
所读经典为公有领域读法对象（§3.3），不取材、不改编、不影射任何既有作品（§3.1），
人物、情节、场景、语言全部当代原创。
"""
from __future__ import annotations

from importlib import import_module
from pathlib import Path

AVAILABLE_CHAPTERS = 48   # 当前章节法源数；随连续推进逐章递增，不预编造
TARGET_CHAPTERS = 50    # 体量刻度对应目标章数（未齐不得宣称完稿）
PLANNED_HAN = 100000
CHAPTERS_GLOB = "b07c[0-9][0-9].py"


def _load_chapters() -> list[dict]:
    pkg = __package__
    files = sorted(Path(__file__).resolve().parent.glob(CHAPTERS_GLOB))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《小诺读三十六计》章号不连续（法源链悬空）")
    if len(chapters) != AVAILABLE_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《小诺读三十六计》章稿 {len(chapters)}/AVAILABLE_CHAPTERS={AVAILABLE_CHAPTERS} 不符，"
            "法源链与章稿数须同步更新（账实相符）"
        )
    if len(chapters) > TARGET_CHAPTERS:
        raise SystemExit("[FAIL] 章稿超出体量刻度对应目标章数")
    return chapters


BOOK = {
    "seq": 7,
    "id": "book20261222_07",
    "source_title": "三十六计",
    "title": "小诺读三十六计",
    "series": "七部读法",
    "ordinal": 102,
    "subtitle_en": "Nova Reads the Thirty-Six Stratagems · Six Readings of a Turn",
    "subtitle_cn": "转圜六法 · 只借刻度，不借人事",
    "position": "经典新读 · 转圜与机变 · 当代原创叙事",
    "genre": "协叙文（CoNarrative）· 书系叙事体",
    "edition": "七部读法书系版 v1.1.0",
    "scale_ref": "题名刻度约 10 万字 → 六卷五十章",
    "tagline": "势不可用尽  ·  转弯留痕  ·  有据可查",
    "symbol": "转",
    "palette": {
        'bg1': [24, 20, 34], 'bg2': [56, 44, 74], 'primary': [190, 166, 214], 'accent': [178, 96, 88],
        'text': [240, 236, 246], 'paper': [242, 238, 246], 'ink': [34, 28, 44], 'mid': [128, 112, 146], 'seal': '转',
    },
    "motif": "turn",
    "volumes": [('01-卷一_识转', '卷一 · 识转'), ('02-卷二_借转', '卷二 · 借转'), ('03-卷三_缓转', '卷三 · 缓转'), ('04-卷四_逆转', '卷四 · 逆转'), ('05-卷五_连转', '卷五 · 连转'), ('06-卷六_转后', '卷六 · 转后')],
    "front": {
        "opening": ["谈判僵到第四轮，对方没让步，我方也没让步，变的是桌上多了一张纸：把争不下的那一条单独圈出来，先不谈。"],
        "preface": ["机变最容易被写成聪明，其实更像一门记账的手艺——每次转弯都得留下依据，下次才接得上，别人才敢跟你转。"],
        "preface_title": "转弯也要留依据",
    },
    "chapters": [],
}
BOOK["chapters"] = _load_chapters()
