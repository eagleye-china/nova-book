"""只读：打印部6已有章节的 no/vol/title/motif 与最后3章 lead，供续写衔接。"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

ROOT = Path(r"D:\Porjects\PyCharm\PySide6\Nova\nova-book\scripts")
sys.path.insert(0, str(ROOT))

rows = []
for f in sorted((ROOT / "series07").glob("b06c[0-9][0-9].py")):
    m = importlib.import_module(f"series07.{f.stem}")
    rows.append(m.CHAPTER)

print("=== 部6 已有 30 章 ===")
for ch in rows:
    print(f"c{ch['no']:02d} 卷{ch.get('vol',1)} {ch['motif']:12s} 《{ch['title']}》")

print("\n=== 最后 3 章 lead（剧情钩子） ===")
for ch in rows[-3:]:
    print(f"\n[c{ch['no']:02d} 《{ch['title']}》]\n{ch['lead']}")

print("\n=== 已有母题集合 ===")
print(sorted({ch["motif"] for ch in rows}))
print("\n=== 已有章题集合 ===")
print(sorted({ch["title"] for ch in rows}))
