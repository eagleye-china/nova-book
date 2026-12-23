"""小诺读三国演义 · 七部读法书系（第 1 部）· 当代协叙文 · 六卷章稿。

清单口径：只取 CSA 2026-12-22 明示的题名刻度《三国演义》与体量刻度（150000 字）。
按《著书宪法》§3.2 / T95 先例，原题只进 source_title 留痕，成品书名由 CSA 直接给定；
所读经典为公有领域读法对象（§3.3），不取材、不改编、不影射任何既有作品（§3.1），
人物、情节、场景、语言全部当代原创。
"""
from __future__ import annotations

from importlib import import_module
from pathlib import Path

AVAILABLE_CHAPTERS = 61   # 当前章节法源数；随连续推进逐章递增，不预编造
TARGET_CHAPTERS = 72    # 体量刻度对应目标章数（未齐不得宣称完稿）
PLANNED_HAN = 150000
CHAPTERS_GLOB = "b01c[0-9][0-9].py"


def _load_chapters() -> list[dict]:
    pkg = __package__
    files = sorted(Path(__file__).resolve().parent.glob(CHAPTERS_GLOB))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《小诺读三国演义》章号不连续（法源链悬空）")
    if len(chapters) != AVAILABLE_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《小诺读三国演义》章稿 {len(chapters)}/AVAILABLE_CHAPTERS={AVAILABLE_CHAPTERS} 不符，"
            "法源链与章稿数须同步更新（账实相符）"
        )
    if len(chapters) > TARGET_CHAPTERS:
        raise SystemExit("[FAIL] 章稿超出体量刻度对应目标章数")
    return chapters


BOOK = {
    "seq": 1,
    "id": "book20261222_01",
    "source_title": "三国演义",
    "title": "小诺读三国演义",
    "series": "七部读法",
    "ordinal": 96,
    "subtitle_en": "Nova Reads the Three Kingdoms · Six Calibrations of a Situation",
    "subtitle_cn": "局面六观 · 只借刻度，不借人事",
    "position": "经典新读 · 局面与权衡 · 当代原创叙事",
    "genre": "协叙文（CoNarrative）· 书系叙事体",
    "edition": "七部读法书系版 v1.1.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷七十二章",
    "tagline": "局有边界  ·  权衡有据  ·  来路可查",
    "symbol": "局",
    "palette": {
        'bg1': [18, 26, 30], 'bg2': [40, 58, 62], 'primary': [198, 166, 102], 'accent': [168, 84, 62],
        'text': [240, 236, 222], 'paper': [244, 240, 228], 'ink': [30, 38, 34], 'mid': [116, 132, 120], 'seal': '局',
    },
    "motif": "balance",
    "volumes": [('01-卷一_开局', '卷一 · 开局'), ('02-卷二_观局', '卷二 · 观局'), ('03-卷三_入局', '卷三 · 入局'), ('04-卷四_拆局', '卷四 · 拆局'), ('05-卷五_持局', '卷五 · 持局'), ('06-卷六_收局', '卷六 · 收局')],
    "front": {
        "opening": ["这本书起念于一张被反复修改的排班表：三班人、两处场地、一套谁都不肯先让的规矩，改到第七版还是有人不服。"],
        "preface": ["读大书最容易上瘾的是胜负，最难看清的是局面。局面不说话，它只把边界摆在那儿，等人自己撞上去。"],
        "preface_title": "局面不说话，边界说话",
    },
    "chapters": [],
}
BOOK["chapters"] = _load_chapters()
