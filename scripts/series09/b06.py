"""小诺读道德经 · 七部读法书系（第 6 部）· 当代协叙文 · 六卷章稿。

清单口径：只取 CSA 2026-12-22 明示的题名刻度《道德经》与体量刻度（100000 字）。
按《著书宪法》§3.2 / T95 先例，原题只进 source_title 留痕，成品书名由 CSA 直接给定；
所读经典为公有领域读法对象（§3.3），不取材、不改编、不影射任何既有作品（§3.1），
人物、情节、场景、语言全部当代原创。
"""
from __future__ import annotations

from importlib import import_module
from pathlib import Path

AVAILABLE_CHAPTERS = 2   # 当前章节法源数；随连续推进逐章递增，不预编造
TARGET_CHAPTERS = 34    # 体量刻度对应目标章数（未齐不得宣称完稿）
PLANNED_HAN = 100000
CHAPTERS_GLOB = "b06c[0-9][0-9].py"


def _load_chapters() -> list[dict]:
    pkg = __package__
    files = sorted(Path(__file__).resolve().parent.glob(CHAPTERS_GLOB))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《小诺读道德经》章号不连续（法源链悬空）")
    if len(chapters) != AVAILABLE_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《小诺读道德经》章稿 {len(chapters)}/AVAILABLE_CHAPTERS={AVAILABLE_CHAPTERS} 不符，"
            "法源链与章稿数须同步更新（账实相符）"
        )
    if len(chapters) > TARGET_CHAPTERS:
        raise SystemExit("[FAIL] 章稿超出体量刻度对应目标章数")
    return chapters


BOOK = {
    "seq": 6,
    "id": "book20261222_06",
    "source_title": "道德经",
    "title": "小诺读道德经",
    "series": "七部读法",
    "ordinal": 101,
    "subtitle_en": "Nova Reads the Dao De Jing · Six Readings of Simplicity",
    "subtitle_cn": "质朴六损 · 只借刻度，不借人事",
    "position": "经典新读 · 质朴与减法 · 当代原创叙事",
    "genre": "协叙文（CoNarrative）· 书系叙事体",
    "edition": "七部读法书系版 v1.0.0",
    "scale_ref": "题名刻度约 10 万字 → 六卷三十四章",
    "tagline": "少即是够  ·  减到能用  ·  不添虚饰",
    "symbol": "朴",
    "palette": {
        'bg1': [30, 30, 28], 'bg2': [62, 62, 56], 'primary': [214, 210, 196], 'accent': [140, 136, 120],
        'text': [242, 240, 232], 'paper': [246, 244, 236], 'ink': [40, 40, 36], 'mid': [148, 146, 136], 'seal': '朴',
    },
    "motif": "plain",
    "volumes": [('01-卷一_见朴', '卷一 · 见朴'), ('02-卷二_损之', '卷二 · 损之'), ('03-卷三_守中', '卷三 · 守中'), ('04-卷四_不争', '卷四 · 不争'), ('05-卷五_若水', '卷五 · 若水'), ('06-卷六_归朴', '卷六 · 归朴')],
    "front": {
        "opening": ["新系统上线前一周，做的最重要一个决定是删掉三块屏：它们做得都很好，只是没人需要。"],
        "preface": ["减法比加法难，难在要替删掉的东西负责。这本书不谈玄，只记那些把复杂收回到够用的人。"],
        "preface_title": "替删掉的东西负责",
    },
    "chapters": [],
}
BOOK["chapters"] = _load_chapters()
