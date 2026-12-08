# -*- coding: utf-8 -*-
"""12-08 现盘重构：500 章质量全核查 + catalog/wordcount 口径。只读。"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # nova-book
sys.path.insert(0, str(ROOT / "scripts"))
import importlib

HAN = re.compile(r"[\u4e00-\u9fff]")
LATIN = re.compile(r"[A-Za-z]")
CH_DIR = ROOT / "scripts" / "series07"

# 合法母题
from series07 import plates07
from series02 import plates02
MOTIFS = set(plates07.MOTIFS) | set(plates02.MOTIFS)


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


def flatten(ch: dict):
    parts = [ch.get("lead", "")]
    for sec in ch.get("sections", []):
        # sec 可能是 (节题, [段落...]) 或 dict
        if isinstance(sec, (tuple, list)):
            head, paras = sec[0], sec[1]
            parts.append(str(head))
            parts.extend(paras if isinstance(paras, (list, tuple)) else [str(paras)])
        elif isinstance(sec, dict):
            parts.append(str(sec.get("text", "")))
    return "".join(parts)


print("=" * 72)
print("500 章全量核查（12-08 现盘）")
print("=" * 72)
grand = 0
all_problems = []
for seq in range(1, 11):
    files = sorted(CH_DIR.glob(f"b{seq:02d}c[0-9][0-9].py"))
    nums = [int(f.stem.split("c")[1]) for f in files]
    total = 0
    probs = []
    for f in files:
        try:
            ch = importlib.import_module(f"series07.{f.stem}").CHAPTER
        except Exception as e:
            probs.append(f"{f.stem}:IMPORT_ERR {type(e).__name__}:{e}")
            continue
        body = flatten(ch)
        n = han(body)
        total += n
        no = ch.get("no", 0)
        stem_no = int(f.stem.split("c")[1])
        issues = []
        if no != stem_no:
            issues.append(f"no={no}≠{stem_no}")
        if ch.get("vol") != vol_of(stem_no):
            issues.append(f"vol={ch.get('vol')}应{vol_of(stem_no)}")
        if n < 2900:
            issues.append(f"正文{n}<2900")
        if len(ch.get("sections", [])) != 5:
            issues.append(f"sections={len(ch.get('sections', []))}")
        if len(ch.get("poem", [])) != 6:
            issues.append(f"poem={len(ch.get('poem', []))}")
        if han(ch.get("caption", "")) > 28:
            issues.append("caption>28")
        if han(ch.get("plate", "")) > 20:
            issues.append("plate>20")
        if ch.get("motif") not in MOTIFS:
            issues.append(f"motif={ch.get('motif')}")
        whole = body + "".join(ch.get("poem", [])) + ch.get("title", "") + ch.get("caption", "") + ch.get("plate", "")
        if LATIN.search(whole):
            issues.append("英文残留")
        if issues:
            probs.append(f"{f.stem}: " + " / ".join(issues))
    missing = [n for n in range(1, 51) if n not in nums]
    grand += total
    status = "OK" if not probs and not missing and len(nums) == 50 else "!!"
    print(f"[{status}] 部{seq:02d}: {len(files)}/50章 连续={nums == list(range(1, len(nums)+1))} "
          f"总正文={total:,} 缺={missing if missing else '无'} 问题章={len(probs)}")
    for p in probs:
        print("        - " + p)
        all_problems.append(p)
print("-" * 72)
print(f"全库正文合计: {grand:,} 汉字    问题总数: {len(all_problems)}")

print()
print("=" * 72)
print("catalog.json / wordcount.json 口径")
print("=" * 72)
cat = json.loads((ROOT / "books" / "catalog.json").read_text(encoding="utf-8"))
books = cat["books"] if isinstance(cat, dict) and "books" in cat else cat
print("catalog 条目数:", len(books))
print("status 分布:", dict(Counter(b.get("status") for b in books)))
new10 = [(b.get("id"), b.get("title") or b.get("short_title"), b.get("status"))
         for b in books
         if str(b.get("id", "")).startswith("book20261204_")
         and b.get("id") not in ("book20261204_01", "book20261204_02")]
for x in new10:
    print("   ", x)
wc = json.loads((ROOT / "reports" / "wordcount.json").read_text(encoding="utf-8"))
print("wordcount 条目数:", len(wc) if isinstance(wc, dict) else "n/a")
