"""只读：打印 series07 各章节中出现的英文片段及上下文。"""
from __future__ import annotations

import importlib
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\Porjects\PyCharm\PySide6\Nova\nova-book\scripts")
sys.path.insert(0, str(ROOT))
LATIN = re.compile(r"[A-Za-z]+")

for seq in range(1, 11):
    for f in sorted((ROOT / "series07").glob(f"b{seq:02d}c[0-9][0-9].py")):
        m = importlib.import_module(f"series07.{f.stem}")
        ch = m.CHAPTER
        parts = [("lead", ch.get("lead", "")), ("title", ch.get("title", "")),
                 ("caption", ch.get("caption", "")), ("plate", ch.get("plate", ""))]
        parts += [("poem", p) for p in ch.get("poem", [])]
        for i, sec in enumerate(ch.get("sections", []), 1):
            t, paras = sec
            parts.append((f"sec{i}标题", t))
            parts += [(f"sec{i}段", p) for p in paras]
        for where, txt in parts:
            hits = LATIN.findall(txt)
            if hits:
                print(f"{f.stem} [{where}] {hits} :: {txt[:110]}")
