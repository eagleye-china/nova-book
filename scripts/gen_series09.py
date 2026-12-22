#!/usr/bin/env python3
"""七部读法书系著书工厂（七部 · 协叙文书系叙事体）。

法源链（实现见 scripts/series_common.py）::

    scripts/series09/bNN.py          每部书：元数据 + 章节装配（PLANNED_CHAPTERS 硬闸）
    scripts/series09/bNNcMM.py       每章：题名 / 母题 / 图注 / 题诗 / 正文各节
    scripts/series09/plates09.py     七部物象母题 → 每章确定性 SVG 图版
    scripts/series09/build.py        章节渲染器（复制进 tools/）
    scripts/series09/make_cover.py   程序化封皮（复制进 tools/）
    → books/2026/12/22/<id>/              卷首六篇 + 章节 md + README
    → articles/2026/12/22/<id>_AllInOne.md 合订本
    → images/2026/12/22/s09-NN-MM.svg     每章一图
    → images/2026/12/22/cover<id>.png     封面

清单口径（《著书宪法》§4 + CSA 2026-12-22 明示）：七部成品书名由 CSA 直接给定
（沿用 T95《小诺读易经》先例），原题名只进 `source_title` 与选题清单留痕，
所读经典为公有领域读法对象（§3.3），不取材 / 不改编 / 不影射（§3.1）。
体例择「书系叙事体」单一不混用（§5.2 乙）：每章一诗一图，诗图编号即指纹，
一册之内零同图（§5.3）。字数按 `[一-龥]` 由 wordcount.py 唯一实测（§5.1）。

运行::

    python scripts/gen_series09.py            # 生成（幂等）
    python scripts/gen_series09.py --check    # 只读幂等校验，零写盘
    python scripts/gen_series09.py --only 1   # 只处理第 1 部

边界：状态保持 writing；writing → sealed 须 CSA 拍板。零 commit / push / tag / PyPI。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from series09.plates09 import MOTIFS, render_plate  # noqa: E402
from series_common import SeriesConfig, series_main  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CFG = SeriesConfig(
    module="series09",
    label="七部读法",
    series_noun="七部书",
    list_name="选题清单 09（12-22 七部）",
    list_path=ROOT / "list-of-books-authored" / "09-20261222七部-选题清单.md",
    tpl_dir=Path(__file__).resolve().parent / "series09",
    img_prefix="s09",
    script="gen_series09.py",
    plates_script="scripts/series09/plates09.py",
    chain_block=(
        "scripts/series09/bNN.py         →  tools/book.json / tools/chapters/chNN.py\n"
        "scripts/series09/bNNcMM.py      →  章节法源（诗 / 图注 / 正文各节）\n"
        "scripts/series09/plates09.py    →  images/s09-NN-MM.svg    →  章首图版\n"
        "tools/book.json                 →  make_cover.py            →  封面 png\n"
        "build.py                        →  README.md + 合订本"
    ),
)
if __name__ == "__main__":
    sys.exit(series_main(CFG, MOTIFS, render_plate))
