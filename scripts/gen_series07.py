#!/usr/bin/env python3
"""夜行十部书系著书工厂（十部 · 协叙文书系叙事体）。

法源链（实现见 `scripts/series_common.py`）::

    scripts/series07/bNN.py          书目元数据 + 章节装配（PLANNED_CHAPTERS 硬闸）
    scripts/series07/bNNcMM.py       每章：题名 / 母题 / 图注 / 题诗 / 正文各节
    scripts/series07/plates07.py     当代夜行母题 → 每章确定性 SVG 图版
    scripts/series07/build.py        章节渲染器（复制进 tools/）
    scripts/series07/make_cover.py   程序化封皮（复制进 tools/）
    → books/2026/12/04/<id>/              卷首六篇 + 章节 md + README
    → articles/2026/12/04/<id>_AllInOne.md 合订本
    → images/2026/12/04/s07-NN-MM.svg     每章一图
    → images/2026/12/04/cover<id>.png      封面

清单口径（《著书宪法》§4 + CSA 2026-12-04 明示）：只取十部题名刻度与
体量刻度（每部 15 万字）；按 §3.2，原清单题名只进 source_title 与选题清单，
成品书名全部原创、全网零同形；人物、情节、场景、语言全部当代原创，
不取材、不改编、不影射任何既有作品。每章一诗一图，诗图编号即指纹，
一册之内零同图。

运行::

    python scripts/gen_series07.py            # 生成（幂等）
    python scripts/gen_series07.py --check    # 只读幂等校验，零写盘
    python scripts/gen_series07.py --only 1   # 只处理第 1 部
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from series07.plates07 import MOTIFS, render_plate  # noqa: E402
from series_common import SeriesConfig, series_main  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

CFG = SeriesConfig(
    module="series07",
    label="夜行十部",
    series_noun="十部书",
    list_name="选题清单 07 夜行十部",
    list_path=ROOT / "list-of-books-authored" / "07夜行十部-选题清单.md",
    tpl_dir=Path(__file__).resolve().parent / "series07",
    img_prefix="s07",
    script="gen_series07.py",
    plates_script="scripts/series07/plates07.py",
    chain_block=(
        "scripts/series07/bNNcMM.py     →  tools/chapters/chNN.py  →  章节 md\n"
        "scripts/series07/plates07.py   →  images/s07-NN-MM.svg    →  章首图版\n"
        "tools/book.json                →  make_cover.py           →  封面 png\n"
        "build.py                       →  README.md + 合订本"
    ),
)


if __name__ == "__main__":
    sys.exit(series_main(CFG, MOTIFS, render_plate))
