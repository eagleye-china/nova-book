# -*- coding: utf-8 -*-
"""部6 剧情摘要：章题/导读/字数/节题 + 首尾段。只读。"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import importlib

HAN = re.compile(r"[\u4e00-\u9fff]")
CH_DIR = ROOT / "scripts" / "series07"


def han(s):
    return len(HAN.findall(s))


def body(ch):
    ps = [ch.get("lead", "")]
    for head, paras in ch["sections"]:
        ps.append(head)
        ps.extend(paras)
    return "".join(ps)


for n in [31, 32, 33, 34, 35, 46, 47, 48, 49, 50]:
    f = CH_DIR / f"b06c{n:02d}.py"
    if not f.exists():
        print(f"c{n:02d}: 未落盘\n")
        continue
    ch = importlib.import_module(f"series07.{f.stem}").CHAPTER
    b = body(ch)
    print(f"===== c{n:02d} 卷{ch.get('vol')} 《{ch['title']}》 motif={ch['motif']} 正文={han(b)} =====")
    print("导读:", ch["lead"])
    print("节题:", " | ".join(h for h, _ in ch["sections"]))
    print("诗:", " / ".join(ch["poem"]))
    first = ch["sections"][0][1][0]
    last = ch["sections"][-1][1][-1]
    print("首段:", first[:90])
    print("尾段:", last[:120])
    print()
