"""小诺读红楼梦 · 七部读法书系（第 2 部）· 当代协叙文 · 六卷章稿。

清单口径：只取 CSA 2026-12-22 明示的题名刻度《红楼梦》与体量刻度（150000 字）。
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
CHAPTERS_GLOB = "b02c[0-9][0-9].py"


def _load_chapters() -> list[dict]:
    pkg = __package__
    files = sorted(Path(__file__).resolve().parent.glob(CHAPTERS_GLOB))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《小诺读红楼梦》章号不连续（法源链悬空）")
    if len(chapters) != AVAILABLE_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《小诺读红楼梦》章稿 {len(chapters)}/AVAILABLE_CHAPTERS={AVAILABLE_CHAPTERS} 不符，"
            "法源链与章稿数须同步更新（账实相符）"
        )
    if len(chapters) > TARGET_CHAPTERS:
        raise SystemExit("[FAIL] 章稿超出体量刻度对应目标章数")
    return chapters


BOOK = {
    "seq": 2,
    "id": "book20261222_02",
    "source_title": "红楼梦",
    "title": "小诺读红楼梦",
    "series": "七部读法",
    "ordinal": 97,
    "subtitle_en": "Nova Reads the Dream of the Red Chamber · Six Readings of a Trace",
    "subtitle_cn": "旧痕六辨 · 只借刻度，不借人事",
    "position": "经典新读 · 旧痕与人事 · 当代原创叙事",
    "genre": "协叙文（CoNarrative）· 书系叙事体",
    "edition": "七部读法书系版 v1.1.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷七十二章",
    "tagline": "痕有来处  ·  人事有凭  ·  不替人断",
    "symbol": "痕",
    "palette": {
        'bg1': [34, 20, 26], 'bg2': [70, 44, 52], 'primary': [214, 158, 150], 'accent': [150, 72, 86],
        'text': [244, 236, 230], 'paper': [246, 238, 232], 'ink': [44, 30, 34], 'mid': [142, 112, 118], 'seal': '痕',
    },
    "motif": "trace",
    "volumes": [('01-卷一_旧痕', '卷一 · 旧痕'), ('02-卷二_寻痕', '卷二 · 寻痕'), ('03-卷三_辨痕', '卷三 · 辨痕'), ('04-卷四_留痕', '卷四 · 留痕'), ('05-卷五_护痕', '卷五 · 护痕'), ('06-卷六_痕外', '卷六 · 痕外')],
    "front": {
        "opening": ["清点旧仓库那天，管档案的岑姨把一只没贴标签的纸箱推到桌角，说这里面没什么值钱的，可谁也不敢扔。"],
        "preface": ["一部大书里最耐读的往往不是热闹，是热闹散了以后留在物件上的那点痕迹。痕迹不解释自己，只等人来认。"],
        "preface_title": "痕迹不解释自己",
    },
    "chapters": [],
}
BOOK["chapters"] = _load_chapters()
