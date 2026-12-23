"""小诺读孙子兵法 · 七部读法书系（第 5 部）· 当代协叙文 · 六卷章稿。

清单口径：只取 CSA 2026-12-22 明示的题名刻度《孙子兵法》与体量刻度（100000 字）。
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
CHAPTERS_GLOB = "b05c[0-9][0-9].py"


def _load_chapters() -> list[dict]:
    pkg = __package__
    files = sorted(Path(__file__).resolve().parent.glob(CHAPTERS_GLOB))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《小诺读孙子兵法》章号不连续（法源链悬空）")
    if len(chapters) != AVAILABLE_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《小诺读孙子兵法》章稿 {len(chapters)}/AVAILABLE_CHAPTERS={AVAILABLE_CHAPTERS} 不符，"
            "法源链与章稿数须同步更新（账实相符）"
        )
    if len(chapters) > TARGET_CHAPTERS:
        raise SystemExit("[FAIL] 章稿超出体量刻度对应目标章数")
    return chapters


BOOK = {
    "seq": 5,
    "id": "book20261222_05",
    "source_title": "孙子兵法",
    "title": "小诺读孙子兵法",
    "series": "七部读法",
    "ordinal": 100,
    "subtitle_en": "Nova Reads the Art of War · Six Readings of Posture",
    "subtitle_cn": "形势六算 · 只借刻度，不借人事",
    "position": "经典新读 · 形势与先算 · 当代原创叙事",
    "genre": "协叙文（CoNarrative）· 书系叙事体",
    "edition": "七部读法书系版 v1.1.0",
    "scale_ref": "题名刻度约 10 万字 → 六卷五十章",
    "tagline": "先算后动  ·  量势而行  ·  不赌运气",
    "symbol": "势",
    "palette": {
        'bg1': [16, 28, 26], 'bg2': [32, 62, 54], 'primary': [150, 196, 158], 'accent': [86, 134, 112],
        'text': [232, 242, 234], 'paper': [236, 244, 236], 'ink': [24, 40, 34], 'mid': [104, 146, 126], 'seal': '势',
    },
    "motif": "contour",
    "volumes": [('01-卷一_先算', '卷一 · 先算'), ('02-卷二_量势', '卷二 · 量势'), ('03-卷三_造势', '卷三 · 造势'), ('04-卷四_任势', '卷四 · 任势'), ('05-卷五_变势', '卷五 · 变势'), ('06-卷六_止势', '卷六 · 止势')],
    "front": {
        "opening": ["投标前四十八小时，项目组没有再改方案，只做了一件事：把能查到的每一项前提重新核了一遍，核出三处站不住的假设。"],
        "preface": ["谈形势容易谈成玄学。把「势」落到可数、可核、可复核的前提上，它才从一句漂亮话变成一张能用的表。"],
        "preface_title": "把势落成可核的表",
    },
    "chapters": [],
}
BOOK["chapters"] = _load_chapters()
