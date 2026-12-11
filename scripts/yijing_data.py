#!/usr/bin/env python3
"""《小诺读易经》章节主稿数据 · 聚合与契约校验（唯一入口）。

三片法源：
  scripts/yijing_data_01.py  第 1—4 章（卷一立界 / 卷二候时）
  scripts/yijing_data_02.py  第 5—8 章（卷三观变 / 卷四持中）
  scripts/yijing_data_03.py  第 9—12 章（卷五相与 / 卷六归实）

本模块只做聚合与校验，不写盘。章节 md 由 tools/build.py 从 CHAPTERS 派生，
生成物禁手改；改内容一律改分片法源 → 重跑 gen_yijing.py → 跑门禁。
"""

from __future__ import annotations

import re

from yijing_data_01 import CHAPTERS as _C1
from yijing_data_02 import CHAPTERS as _C2
from yijing_data_03 import CHAPTERS as _C3
from yijing_plates import CAPTIONS

CHAPTERS: list[dict] = [*_C1, *_C2, *_C3]

_HAN = re.compile(r"[一-龥]")

# 六卷：卷名 / 主题 / 物理目录（与章节 folder 一一对应）
VOLUMES: list[tuple[str, str, str]] = [
    ("卷一 · 立界", "分界与位置", "01-卷一_立界"),
    ("卷二 · 候时", "时机与回撤", "02-卷二_候时"),
    ("卷三 · 观变", "变更与留痕", "03-卷三_观变"),
    ("卷四 · 持中", "判据与早信号", "04-卷四_持中"),
    ("卷五 · 相与", "契约与依赖方向", "05-卷五_相与"),
    ("卷六 · 归实", "状态回环与如实", "06-卷六_归实"),
]


def validate() -> None:
    """法源链自检：章号、卷归属、六节体例、概念速查、产出物、图注契约。"""
    assert len(CHAPTERS) == 12, f"章数应为 12，实为 {len(CHAPTERS)}"
    assert [c["no"] for c in CHAPTERS] == list(range(1, 13)), "章号不连续"
    folders = {v[2] for v in VOLUMES}
    for c in CHAPTERS:
        no = c["no"]
        assert c["folder"] in folders, f"第 {no} 章卷目录不在 VOLUMES：{c['folder']}"
        expect_folder = VOLUMES[(no - 1) // 2][2]
        assert c["folder"] == expect_folder, f"第 {no} 章卷归属错位"
        assert c["byline"] == "小诺（Nova）", f"第 {no} 章署名不符"
        assert len(c["concepts"]) == 4, f"第 {no} 章概念速查应为 4 条"
        assert len(c["sections"]) == 6, f"第 {no} 章应为六节体例"
        assert c["sections"][0][0] == "本章图版", f"第 {no} 章首节应为本章图版"
        assert c["deliverable"][0] == "本章产出物（可核对）"
        assert len(c["deliverable"][1]) >= 3, f"第 {no} 章产出物不足"
        cap = CAPTIONS[no]
        assert len(_HAN.findall(cap)) <= 28, f"第 {no} 章图注超 28 汉字"
        assert c["sections"][0][1][1] == f"> 图注：{cap}", f"第 {no} 章图注与图版契约不一致"
        for heading, paras in c["sections"]:
            assert heading and paras and all(p.strip() for p in paras), f"第 {no} 章有空节"


if __name__ == "__main__":
    import json

    validate()
    total = len(_HAN.findall(json.dumps(CHAPTERS, ensure_ascii=False)))
    print(f"✅ 法源自检通过：{len(CHAPTERS)} 章 · {len(VOLUMES)} 卷 · 主稿约 {total:,} 汉字")
