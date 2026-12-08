#!/usr/bin/env python3
"""数之器书系《十进制计算机》著书工厂（单部 · 协叙文叙事体）。

法源链（实现见 `scripts/series_common.py`）::

    scripts/series06/b01.py          书目元数据 + 章节装配（PLANNED_CHAPTERS 硬闸）
    scripts/series06/b01cMM.py       每章：题名 / 母题 / 图注 / 题诗 / 正文各节
    scripts/series06/plates06.py     六种 decimals 母题 → 每章确定性 SVG 图版
    scripts/series06/build.py        章节渲染器（复制进 tools/）
    scripts/series06/make_cover.py   程序化封皮（复制进 tools/）
    → books/2026/12/04/book20261204_01/   卷首六篇 + 章节 md + README
    → articles/2026/12/04/<id>_AllInOne.md 合订本
    → images/2026/12/02/s06-01-MM.svg     每章一图
    → images/2026/12/04/cover20261204_01.png 封面

清单口径（《著书宪法》§4 + CSA 2026-12-04 明示）：只取题名刻度《十进制计算机》
与体量刻度；人物、情节、场景、语言全部当代原创，不取材、不改编、不影射。
每章一诗一图，诗图编号即指纹，一册之内零同图（六母题 × 不同 seed）。

运行::

    python scripts/gen_series06.py            # 生成（幂等）
    python scripts/gen_series06.py --check    # 只读幂等校验，零写盘
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from series06.plates06 import MOTIFS, render_plate  # noqa: E402
from series_common import SeriesConfig, series_main  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

CFG = SeriesConfig(
    module="series06",
    label="数之器书系",
    series_noun="一部书",
    list_name="选题清单 06 数之器",
    list_path=ROOT / "list-of-books-authored" / "06数之器-十进制计算机-选题清单.md",
    tpl_dir=Path(__file__).resolve().parent / "series06",
    img_prefix="s06",
    script="gen_series06.py",
    plates_script="scripts/series06/plates06.py",
    chain_block=(
        "scripts/series06/b01cMM.py     →  tools/chapters/chNN.py  →  章节 md\n"
        "scripts/series06/plates06.py   →  images/s06-01-MM.svg    →  章首图版\n"
        "tools/book.json                →  make_cover.py           →  封面 png\n"
        "build.py                       →  README.md + 合订本"
    ),
)


if __name__ == "__main__":
    sys.exit(series_main(CFG, MOTIFS, render_plate))
