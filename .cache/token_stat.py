"""只读：统计 series07 章节正文里所有拉丁 token 及频次（供设计替换表）。"""
from __future__ import annotations

import importlib
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\Porjects\PyCharm\PySide6\Nova\nova-book\scripts")
sys.path.insert(0, str(ROOT))
LATIN = re.compile(r"[A-Za-z]+")

cnt: Counter = Counter()
where: dict[str, set[str]] = {}
for f in sorted((ROOT / "series07").glob("b[0-9][0-9]c[0-9][0-9].py")):
    m = importlib.import_module(f"series07.{f.stem}")
    ch = m.CHAPTER
    parts = [ch.get("lead", ""), ch.get("title", ""), ch.get("slug", ""),
             ch.get("caption", ""), ch.get("plate", "")]
    parts += list(ch.get("poem", []))
    for sec in ch.get("sections", []):
        t, paras = sec
        parts.append(t)
        parts.extend(paras)
    for tok in LATIN.findall("".join(parts)):
        cnt[tok] += 1
        where.setdefault(tok, set()).add(f.stem)

print("=== series07 章节拉丁 token 频次 ===")
for tok, n in cnt.most_common():
    files = sorted(where[tok])
    print(f"{tok:12s} {n:4d}  涉及 {len(files):2d} 章  例: {files[:6]}")
print(f"=== 合计 {sum(cnt.values())} 处 / {len(cnt)} 种 token ===")
