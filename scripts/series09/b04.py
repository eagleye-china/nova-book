"""小诺读西游记 · 七部读法书系（第 4 部）· 当代协叙文 · 六卷章稿。

清单口径：只取 CSA 2026-12-22 明示的题名刻度《西游记》与体量刻度（150000 字）。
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
CHAPTERS_GLOB = "b04c[0-9][0-9].py"


def _load_chapters() -> list[dict]:
    pkg = __package__
    files = sorted(Path(__file__).resolve().parent.glob(CHAPTERS_GLOB))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《小诺读西游记》章号不连续（法源链悬空）")
    if len(chapters) != AVAILABLE_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《小诺读西游记》章稿 {len(chapters)}/AVAILABLE_CHAPTERS={AVAILABLE_CHAPTERS} 不符，"
            "法源链与章稿数须同步更新（账实相符）"
        )
    if len(chapters) > TARGET_CHAPTERS:
        raise SystemExit("[FAIL] 章稿超出体量刻度对应目标章数")
    return chapters


BOOK = {
    "seq": 4,
    "id": "book20261222_04",
    "source_title": "西游记",
    "title": "小诺读西游记",
    "series": "七部读法",
    "ordinal": 99,
    "subtitle_en": "Nova Reads the Journey to the West · Six Readings of a Road",
    "subtitle_cn": "路途六记 · 只借刻度，不借人事",
    "position": "经典新读 · 路途与进程 · 当代原创叙事",
    "genre": "协叙文（CoNarrative）· 书系叙事体",
    "edition": "七部读法书系版 v1.1.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷七十二章",
    "tagline": "路要一步一步  ·  关口有据  ·  同行有数",
    "symbol": "程",
    "palette": {
        'bg1': [30, 26, 18], 'bg2': [66, 58, 38], 'primary': [218, 188, 118], 'accent': [166, 118, 66],
        'text': [244, 238, 222], 'paper': [246, 240, 224], 'ink': [42, 36, 24], 'mid': [140, 128, 96], 'seal': '程',
    },
    "motif": "milestone",
    "volumes": [('01-卷一_起程', '卷一 · 起程'), ('02-卷二_问路', '卷二 · 问路'), ('03-卷三_择路', '卷三 · 择路'), ('04-卷四_险路', '卷四 · 险路'), ('05-卷五_同路', '卷五 · 同路'), ('06-卷六_归程', '卷六 · 归程')],
    "front": {
        "opening": ["发车那天没仪式，只有一张手画的路线图贴在挡风玻璃后面，图上有九个点，最后一个点被人用铅笔圈过两遍。"],
        "preface": ["远的路不靠一口气撑下来，靠的是每一段都能说清走到了哪儿、下一处该问谁。把里程记实，比把决心喊响管用。"],
        "preface_title": "把里程记实",
    },
    "chapters": [],
}
BOOK["chapters"] = _load_chapters()
