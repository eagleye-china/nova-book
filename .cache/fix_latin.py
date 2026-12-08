"""一次性：把 series07 章节法源里的中拉混排型号/缩写统一改成纯中文。
只处理章节文件 bNNcMM.py（法源），不碰 bNN.py 元数据（英文副题合法）、
不碰 build.py / plates07.py / motif 常量。二进制替换，原样保留换行符。
按 CHAPTER_SPEC §4「禁英文」+ CO_NARRATIVE_STANDARD §4.4「中拉混排合法」自查。
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\Porjects\PyCharm\PySide6\Nova\nova-book\scripts\series07")

# 有序：长短语优先；同一词根的兜底放最后
RULES: list[tuple[str, str]] = [
    ("一张A4纸", "一张纸"),
    ("A4纸满满一张", "整整一张纸"),
    ("也 QC 过", "也做过质检"),
    ("IP在别人手里", "网络地址在别人手里"),
    ("C3-17", "三型十七"),
    ("C3-24", "三型二四"),
    ("C3-31", "三型三一"),
    ("C3系列", "三型"),
    ("老B型", "老乙型"),
    ("A4纸", "白纸"),
    ("B型", "乙型"),
    ("C3", "三型"),
]

hits: Counter = Counter()
changed: list[str] = []
for f in sorted(ROOT.glob("b[0-9][0-9]c[0-9][0-9].py")):
    raw = f.read_bytes()
    text = raw.decode("utf-8")
    new = text
    for old, rep in RULES:
        n = new.count(old)
        if n:
            hits[old] += n
            new = new.replace(old, rep)
    if new != text:
        f.write_bytes(new.encode("utf-8"))
        changed.append(f.name)

print("=== 替换命中 ===")
for old, rep in RULES:
    if hits[old]:
        print(f"  {old!r:22s} -> {rep!r:14s}  {hits[old]} 处")
print(f"=== 改写文件 {len(changed)} 个: {', '.join(changed)} ===")

# 替换后零残留核验（章节正文口径，排除 motif 常量与 docstring 之外的键名）
import importlib
import re
import sys

sys.path.insert(0, str(ROOT.parent))
LATIN = re.compile(r"[A-Za-z]+")
left = []
for f in sorted(ROOT.glob("b[0-9][0-9]c[0-9][0-9].py")):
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
        left.append((f.stem, tok))
print(f"=== 替换后章节正文拉丁残留: {len(left)} 处 ===")
if left:
    print(left[:40])
