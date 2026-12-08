# -*- coding: utf-8 -*-
"""封版前终审：原创性 / 零同形 / 印记 / 诗图 / 规格。只读。"""
import hashlib
import importlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

SCRIPTS = ROOT / "scripts"
HAN = re.compile(r"[\u4e00-\u9fff]")
LATIN_WORD = re.compile(r"[A-Za-z]{2,}")

print("=" * 72)
print("封版前终审（12-08）")
print("=" * 72)

# ---- 1) 全库 bNN.py 元数据：印记 / 书名 / 系列 ----
metas = []
for f in sorted(SCRIPTS.glob("series0*/b[0-9][0-9].py")):
    try:
        m = importlib.import_module(f"{f.parent.name}.{f.stem}")
        b = m.BOOK
        metas.append((f.parent.name, f.stem, b))
    except Exception:
        pass

# 印记（palette.seal 优先，其次 symbol）
seals = []
for pkg, stem, b in metas:
    s = (b.get("palette") or {}).get("seal") or b.get("symbol")
    if s:
        seals.append((pkg, stem, s))
seal_dup = [(s, [f"{p}/{t}" for p, t, x in seals if x == s])
            for s, c in Counter(x for _, _, x in seals).items() if c > 1]
print(f"[印记] 全库 {len(seals)} 部取印，重复: {len(seal_dup)}")
for s, who in seal_dup[:12]:
    print("   ", s, who)

# 书名字面全库零重复（catalog.json 为事实源）
cat = json.loads((ROOT / "books" / "catalog.json").read_text(encoding="utf-8"))
books = cat["books"] if isinstance(cat, dict) and "books" in cat else cat
titles = []
for b in books:
    t = b.get("title") or b.get("short_title") or b.get("name")
    if t:
        titles.append(t)
t_dup = [(t, c) for t, c in Counter(titles).items() if c > 1]
print(f"[书名] catalog {len(books)} 部，字面重复: {len(t_dup)} {t_dup[:8]}")

# ---- 2) 章节：章题 / 诗 / 英文 / 图注 ----
chapters = []
for f in sorted(SCRIPTS.glob("series0*/b[0-9][0-9]c[0-9][0-9].py")):
    try:
        ch = importlib.import_module(f"{f.parent.name}.{f.stem}").CHAPTER
        chapters.append((f.parent.name, f.stem, ch))
    except Exception:
        pass

# series07 内部 500 章：章题零重复
s07 = [x for x in chapters if x[0] == "series07"]
t7 = [c["title"] for _, _, c in s07]
t7_dup = [(t, c) for t, c in Counter(t7).items() if c > 1]
print(f"[章题] series07 {len(s07)} 章，重复: {len(t7_dup)} {t7_dup[:8]}")

# 每部内章题零重复（全库所有 series）
per_book_dup = []
for pkg in sorted({p for p, _, _ in chapters}):
    bybook = defaultdict(list)
    for p, stem, ch in chapters:
        if p == pkg:
            bybook[stem.split("c")[0]].append(ch["title"])
    for bk, ts in bybook.items():
        d = [(t, c) for t, c in Counter(ts).items() if c > 1]
        if d:
            per_book_dup.append((pkg, bk, d))
print(f"[章题] 各书内部重复: {len(per_book_dup)}")
for x in per_book_dup[:8]:
    print("   ", x)

# 整首诗零复用（全库）
poems = ["\n".join(c["poem"]) for _, _, c in chapters]
p_dup = [(p[:40].replace("\n", "/"), n) for p, n in Counter(poems).items() if n > 1]
print(f"[诗] 全库 {len(poems)} 首，整首复用: {len(p_dup)}")
for x in p_dup[:8]:
    print("   ", x)

# 诗单行高频（>3 次，提示模板化）
lines = [ln for _, _, c in chapters for ln in c["poem"]]
hot = [(ln, n) for ln, n in Counter(lines).items() if n > 3]
print(f"[诗] 单行出现 >3 次: {len(hot)} {hot[:8]}")

# 章节内容零英文（series07 全书，含诗/图注/图版/节题/正文）
lat = []
for pkg, stem, ch in s07:
    text = ch.get("lead", "") + "".join(
        p for sec in ch["sections"] for p in ([sec[0]] + list(sec[1]))
    ) + "".join(ch["poem"]) + ch.get("title", "") + ch.get("caption", "") + ch.get("plate", "")
    w = LATIN_WORD.findall(text)
    if w:
        lat.append((stem, sorted(set(w))))
print(f"[中拉混排] series07 章节正文英文单词残留: {len(lat)} {lat[:8]}")

# 图注 / plate 规格
cap_bad = [(s, len(HAN.findall(c["caption"]))) for p, s, c in s07 if len(HAN.findall(c["caption"])) > 28]
plate_bad = [(s, len(HAN.findall(c["plate"]))) for p, s, c in s07 if len(HAN.findall(c["plate"])) > 20]
print(f"[图注] >28 字: {len(cap_bad)} {cap_bad[:5]}   [图版描述] >20 字: {len(plate_bad)} {plate_bad[:5]}")

# ---- 3) 生成物：图版字节唯一 / 封面规格 ----
plates = sorted((ROOT / "images" / "2026" / "12" / "04").glob("s07-*.svg"))
hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in plates]
h_dup = len(hashes) - len(set(hashes))
print(f"[图版] series07 生成 {len(plates)} 幅，字节唯一 {len(set(hashes))}，同图 {h_dup}")
print(f"[图版] 编号覆盖: {sorted({p.stem.split('-')[1] for p in plates})}")

covers = sorted((ROOT / "images" / "2026" / "12" / "04").glob("cover20261204_*.png"))
print(f"[封面] 12-04 生成的封面: {len(covers)} 张")
try:
    from PIL import Image
    for p in covers:
        with Image.open(p) as im:
            print(f"    {p.name} {im.size[0]}×{im.size[1]}")
except Exception as e:
    print("    PIL 读取失败:", e)

# ---- 4) 生成物 md 英文残留抽查（章节正文，排除卷首/工具） ----
md_lat = []
for p in sorted((ROOT / "books" / "2026" / "12" / "04").glob("book20261204_*/0*-卷*/*.md")):
    t = p.read_text(encoding="utf-8")
    w = sorted(set(LATIN_WORD.findall(t)))
    if w:
        md_lat.append((str(p.relative_to(ROOT)), w))
print(f"[生成物 md] 含英文单词的章节文件: {len(md_lat)}")
for x in md_lat[:6]:
    print("   ", x)

print("=" * 72)
bad = len(seal_dup) + len(t_dup) + len(t7_dup) + len(per_book_dup) + len(p_dup) + len(lat) + len(cap_bad) + len(plate_bad) + h_dup
print(f"终审硬性问题合计: {bad}")
