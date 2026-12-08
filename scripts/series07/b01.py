"""《暗码无光》· 夜行十部书系（单部）· 当代协叙文 · 六卷五十章。

清单口径：只取 CSA 2026-12-04 明示的题名刻度《白帽夜行》与体量刻度（15 万字）。
按《著书宪法》§3.2，原题只进 source_title 留痕，成品书名《暗码无光》全网原创零同形；
人物、情节、场景、语言全部当代原创，不取材、不改编、不影射任何既有作品。

章稿体例：一章一文件（b01cMM.py，各导出 CHAPTER），按文件序自动装配。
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
    files = sorted(Path(__file__).resolve().parent.glob("b01c[0-9][0-9].py"))
    chapters = [import_module(f"{pkg}.{p.stem}").CHAPTER for p in files]
    chapters.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in chapters] != list(range(1, len(chapters) + 1)):
        raise SystemExit("[FAIL] 《暗码无光》章号不连续（法源链悬空）")
    if len(chapters) < PLANNED_CHAPTERS:
        raise SystemExit(
            f"[FAIL] 《暗码无光》章稿 {len(chapters)}/{PLANNED_CHAPTERS} 章，"
            f"预估体量 {PLANNED_HAN:,} 汉字为目标下限；章稿未齐不得渲染（半成品不入库）。"
        )
    return chapters


BOOK = {
    "seq": 1,
    "id": "book20261204_03",
    "source_title": "白帽夜行",
    "title": "暗码无光",
    "series": "夜行十部",
    "ordinal": 78,
    "subtitle_en": "Where No Code Speaks: The Keepers of the Silent Gate",
    "subtitle_cn": "无声处，有人替你把门守住",
    "position": "网络安全 · 白帽巡守 · 当代技术伦理",
    "genre": "协叙文（CoNarrative）· 风部",
    "edition": "夜行十部书系版 v1.0.0",
    "scale_ref": "题名刻度约 15 万字 → 六卷五十章",
    "tagline": "暗处有码  ·  无声有守  ·  门后有人",
    "symbol": "巡",
    "palette": {
        'bg1': [14, 20, 26],
        'bg2': [28, 40, 50],
        'primary': [110, 180, 190],
        'accent': [210, 120, 70],
        'text': [232, 238, 240],
        'paper': [238, 240, 240],
        'ink': [22, 32, 40],
        'mid': [110, 126, 134],
        'seal': '巡',
    },
    "motif": "screen",
    "volumes": [
        ('01-卷一_暗室', '卷一 · 暗室'),
        ('02-卷二_无声', '卷二 · 无声'),
        ('03-卷三_漏洞', '卷三 · 漏洞'),
        ('04-卷四_追影', '卷四 · 追影'),
        ('05-卷五_封门', '卷五 · 封门'),
        ('06-卷六_见光', '卷六 · 见光'),
    ],
    "front": {
        "opening": [
            '这部书起念于一个很少被人看见的瞬间：夜里两点，监控屏前的人按下确认键，把一次异常拦在门内。第二天没人知道发生过什么，而他没有说。',
        ],
        "preface": [
            '协叙文写当代事，也写不出声的守护。白帽不是传说里的侠，是坐在屏幕前、把别人的漏洞当成自己责任的人。',
        ],
        "preface_title": '守门的人，不写在新闻里',
    },
    "chapters": [],  # 由 _load_chapters() 装配
}

BOOK["chapters"] = _load_chapters()
