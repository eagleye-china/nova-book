"""只读核查：series07 全部章节的 章号→卷 映射、章号连续性、诗/图注/母题规格。
不通过 bNN.py（避免硬闸），直接 import 各章节文件。
"""
from __future__ import annotations

import importlib
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\Porjects\PyCharm\PySide6\Nova\nova-book\scripts")
sys.path.insert(0, str(ROOT))

HAN = re.compile(r"[\u4e00-\u9fff]")
LATIN = re.compile(r"[A-Za-z]")


def vol_of(no: int) -> int:
    if no <= 8:
        return 1
    if no <= 16:
        return 2
    if no <= 25:
        return 3
    if no <= 33:
        return 4
    if no <= 42:
        return 5
    return 6


def han(s: str) -> int:
    return len(HAN.findall(s))


def chapter_text(ch: dict) -> str:
    parts = [ch.get("lead", ""), ch.get("title", ""),
             ch.get("caption", ""), ch.get("plate", "")]
    parts += list(ch.get("poem", []))
    for sec in ch.get("sections", []):
        _title, paras = sec
        parts.append(_title)
        parts.extend(paras)
    return "".join(parts)


def chapter_han(ch: dict) -> int:
    """正文口径：lead + 各节段落（不含节标题，与既有核查一致）。"""
    parts = [ch.get("lead", "")]
    for sec in ch.get("sections", []):
        _title, paras = sec
        parts.extend(paras)
    return han("".join(parts))


print("=== series07 全量章节只读核查 ===")
grand = 0
for seq in range(1, 11):
    prefix = f"b{seq:02d}c"
    files = sorted((ROOT / "series07").glob(f"{prefix}[0-9][0-9].py"))
    rows = []
    for f in files:
        m = importlib.import_module(f"series07.{f.stem}")
        rows.append((f.stem, m.CHAPTER))

    nos = sorted(ch["no"] for _, ch in rows)
    contiguous = nos == list(range(1, len(rows) + 1)) and len(rows) == 50
    bad_vol = [(stem, ch["no"], ch.get("vol", 1), vol_of(ch["no"]), ch.get("title"))
               for stem, ch in rows if ch.get("vol", 1) != vol_of(ch["no"])]
    short = [(stem, ch["no"], chapter_han(ch)) for stem, ch in rows if chapter_han(ch) < 2900]
    bad_poem = [(stem, ch["no"], len(ch.get("poem", []))) for stem, ch in rows if len(ch.get("poem", [])) != 6]
    bad_sec = [(stem, ch["no"], len(ch.get("sections", []))) for stem, ch in rows if len(ch.get("sections", [])) != 5]
    cap_over = [(stem, ch["no"], han(ch.get("caption", ""))) for stem, ch in rows if han(ch.get("caption", "")) > 28]
    plate_over = [(stem, ch["no"], han(ch.get("plate", ""))) for stem, ch in rows if han(ch.get("plate", "")) > 20]
    latin = [stem for stem, ch in rows if LATIN.search(chapter_text(ch))]
    total = sum(chapter_han(ch) for _, ch in rows)
    grand += total
    vols: dict[int, int] = {}
    for _, ch in rows:
        vols[ch.get("vol", 1)] = vols.get(ch.get("vol", 1), 0) + 1

    flag = "OK" if (contiguous and not bad_vol and not short and not bad_poem
                    and not bad_sec and not cap_over and not plate_over and not latin) else "!!"
    print(f"[{flag}] 部{seq:02d}: {len(rows):2d}/50章 连续={contiguous} 卷分布={dict(sorted(vols.items()))} 正文汉字={total:,}")
    if bad_vol:
        print(f"        卷错标 {len(bad_vol)} 处: {bad_vol}")
    if short:
        print(f"        正文<2900 {len(short)} 处: {short[:12]}")
    if bad_poem:
        print(f"        诗行数≠6: {bad_poem[:12]}")
    if bad_sec:
        print(f"        节数≠5: {bad_sec[:12]}")
    if cap_over:
        print(f"        图注>28字: {cap_over[:12]}")
    if plate_over:
        print(f"        plate>20字: {plate_over[:12]}")
    if latin:
        print(f"        英文残留: {latin[:12]}")

print(f"=== 全库正文汉字合计(lead+sections, 非最终 wordcount 口径): {grand:,} ===")
