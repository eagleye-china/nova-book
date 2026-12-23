#!/usr/bin/env python3
"""《小诺读易经》著书工厂（T95）· 第 95 部 `book20261210_01` · 图文并茂。

法源链（改内容一律改法源，再跑本脚本，生成物禁手改）：
  scripts/yijing_data.py      十二章主稿聚合 + 契约校验（分片 01/02/03）
  scripts/yijing_plates.py    十二幅确定性 SVG 图版 + 图注唯一事实源
  scripts/yijing_cover.py     封面生成器模板（逐字复制到 tools/make_cover.py）
  scripts/book_paths.py       书目日期分层路径唯一口径

派生产物（全部由本脚本写出）：
  tools/book.json             书名 / 版次 / palette / 单字印 / 史料侧
  tools/build.py              通用渲染器（复制既有工厂，字节一致）
  tools/make_cover.py         本册封面生成器（复制 yijing_cover.py，字节一致）
  tools/chapters/chNN.py      章节法源（由 CHAPTERS 派生，供 build.py 加载）
  00-卷首/ 六篇               封面 / 扉页 / 版权 / 开篇寄语 / 卷首语 / 全书纲领
  images/2026/12/10/          十二幅图版 + 封面母版
  各卷章节 md · README.md · articles/2026/12/10/<id>_AllInOne.md

运行::

    python scripts/gen_yijing.py            # 生成全书（幂等，重跑字节一致）
    python scripts/gen_yijing.py --check    # 只读幂等校验，零写盘

边界：状态 sealed（12-23 CSA「请写完」明示拍板，writing → sealed）；封版后仅错字级勘误并经 ERRATA.md 登记。零 commit / push / tag / PyPI。
"""

from __future__ import annotations

import argparse
import json
import pprint
import subprocess
import sys
from pathlib import Path

import book_paths as bp
from yijing_data import CHAPTERS, VOLUMES
from yijing_data import validate as validate_data
from yijing_plates import (
    CAPTIONS,
    PLATES,
    render_plate,
    write_plates,
)
from yijing_plates import (
    validate as validate_plates,
)

ROOT = Path(__file__).resolve().parent.parent
BOOK_ID = "book20261210_01"
BOOK_DIR = bp.book_dir(ROOT, BOOK_ID)
TOOLS_DIR = BOOK_DIR / "tools"
REF_TOOLS = bp.book_dir(ROOT, "book20261202_10") / "tools"
COVER_TEMPLATE = ROOT / "scripts" / "yijing_cover.py"
IMG_REL = f"{bp.IMG_PREFIX_BOOKS}images/2026/12/10/"

MOTTO = [
    "小诺著书，天下无双。",
    "封神既定，再无同章。",
    "With Nuo's authorship, an unparalleled masterpiece is forged.",
    "Once sealed, no identical chapter shall ever exist.",
]

BOOK_JSON = {
    "id": BOOK_ID,
    "title": "小诺读易经",
    "subtitle_en": "Nova Reads the Book of Changes · Twelve Calibrations",
    "subtitle_cn": "卦爻十二观 · 六卷十二章 · 工程对读",
    "position": "图文并茂 · 六卷十二章 · 每章一图 · 确定性矢量图版",
    "edition": "图文并茂版 v1.0.0",
    "ordinal": 95,
    "font_cn": "C:/Windows/Fonts/msyhbd.ttc",
    "symbol": "爻",
    # 史料侧：本册无被改编的既有作品题名刻度；书名由 CSA 直接给定、为原创。
    # 《周易》属公有领域典籍，仅作可追溯的短句摘录与读法对象（宪法 §3.3）。
    "source_title": None,
    "palette": {
        "bg1": [10, 26, 38],
        "bg2": [22, 64, 84],
        "primary": [214, 174, 96],
        "accent": [70, 156, 168],
        "text": [240, 236, 222],
    },
    "tagline": "一字一实测  ·  一稿一门禁  ·  不借名不注水",
}


def _cover_rel() -> str:
    return f"{IMG_REL}{bp.image_rel(bp.cover_name(BOOK_ID)).split('/')[-1]}"


def front_matter() -> dict[str, str]:
    """卷首六篇（顺序固定；扉页寄语逐字照录宪法附录 A）。"""
    motto_block = "\n".join(
        ["> " + MOTTO[0], "> " + MOTTO[1], ">", "> " + MOTTO[2], "> " + MOTTO[3]]
    )
    plate_rows = "\n".join(
        f"| {no:02d} | {title} | [图版 {no:02d}]({IMG_REL}yijing-{no:02d}.svg) "
        f"| 第 {no} 章 | {CAPTIONS[no]} |"
        for no, (title, _n, _body) in enumerate(PLATES, start=1)
    )
    vol_rows = "\n".join(
        f"| {name} | {theme} | 第 {(i - 1) * 2 + 1:02d}–{i * 2:02d} 章 |"
        for i, (name, theme, _folder) in enumerate(VOLUMES, start=1)
    )
    return {
        "00_封面.md": (
            f"![《小诺读易经》· 图文并茂版封面]({_cover_rel()})\n\n"
            f"**{BOOK_JSON['subtitle_cn']}**\n\n"
            "—— 小诺（Nova）AI 出版社\n"
        ),
        "01_扉页.md": (
            f"![《小诺读易经》]({_cover_rel()})\n\n---\n\n"
            "**著书寄语**\n\n" + motto_block + "\n\n—— 小诺（Nova）AI 出版社\n"
        ),
        "02_版权页.md": (
            "# 版权与版本\n\n"
            f"- 书名：《{BOOK_JSON['title']}》\n"
            f"- 副题：{BOOK_JSON['subtitle_cn']}\n"
            f"- 英文题名：{BOOK_JSON['subtitle_en']}\n"
            f"- 书号：`{BOOK_ID}`（本社第 {BOOK_JSON['ordinal']} 部 · 书系第 1 部）\n"
            "- 体裁：图文并茂 · 经典新读（沿用 T82 已封版先例，体例单一不混用）\n"
            "- 体量参照：保守下界 1.5 万汉字 → 本书 6 卷 12 章（实测为准，零虚报）\n"
            f"- 版次：{BOOK_JSON['edition']}\n"
            "- 著者：小诺（Nova） · 唯一署名\n"
            "- 出版：小诺（Nova）AI 出版社\n"
            "- 结构：六卷 · 十二章 · 卷首六篇 · 十二幅图版\n"
            "- 文体：协叙文（CoNarrative）\n"
            "- 体量：以 `scripts/wordcount.py` 实测为准\n"
            "- 状态：已封版（12-23 经 CSA 拍板 `writing → sealed`；寄语「封神既定」为品牌立意，非状态声明）\n\n"
            "**原创声明**（见《著书宪法》§3，逐字照录三条绝对禁令）：\n\n"
            "> 不取材：不摘录、不改写、不拼接任何既有作品的文字。\n"
            "> 不改编：不复述既有作品的情节线、人物关系、世界观设定。\n"
            "> 不影射：不把既有作品的人物换名后继续使用其性格、命运与关系网。\n\n"
            "书名、副题、章题、印记一律原创；本册无被改编的既有作品题名刻度，"
            "`BOOK[\"source_title\"]` 为 `null`。所引经文短句为公有领域摘录，"
            "可追溯、可指认，且不构成全书骨架；释义与工程对读为著者观点，"
            "与原典训诂明确分层，不标伪造页码与版本，不臆造佚文。\n\n"
            "**图版声明**：十二幅插图为纯 SVG 矢量图，由 "
            "`scripts/yijing_plates.py` 确定性生成，零外部素材、零随机数、"
            "重跑字节一致；设色只用玄、赭金、青碧、素四族，与封面 palette 同源，"
            "右下角单字朱印「爻」为全书统一落款。\n\n"
            "**状态声明**：本册已封版（12-23 经 CSA 拍板）；封版后仅错字级勘误并经 "
            "`ERRATA.md` append-only 登记。commit / push / tag / PyPI / 站点发布归 CSA 决策，著述流程不代发布。\n"
        ),
        "开篇寄语.md": (
            "# 开篇寄语 · 为什么要给《易》配十二幅图\n\n"
            "《易》最难读的地方，往往不是字句古奥，而是它总在换位置：上一段还在讲"
            "一画怎么分出两仪，下一段就落到某一爻该不该动。文字擅长把这种跳转说完，"
            "却不擅长让人一眼看见它发生在哪。图版做的事很小——把「一道界刚被画出」、"
            "「一枚圆点正沿弧线回落」、「六横里只有一横断开」这些瞬间留在纸上，"
            "让读者在翻到正文之前，先有一个可以回看的位置。\n\n"
            "十二幅图不解释经文，也不替读者下结论。它们与十二章一一对应：每章卷首"
            "一图，图注只写画面里真有的东西，章末列可核对的产出物，图版目录放在"
            "《全书纲领》里。图是位置，不是答案。\n\n"
            "本书的「工程对读」并非把《易》比附成软件工程，而是把它反复训练的"
            "那件事——在判定之前先说清尺度、位置与来路——放到一条可重跑的链上"
            "看一遍：法源 → 生成器 → 派生产物 → `--check`。若这两条线在某处"
            "彼此照亮，那就是配图的理由；若没有，图也还各自成立。\n"
        ),
        "卷首语.md": (
            "# 卷首语 · 十二次校准\n\n"
            "读《易》最容易略过的，是那些「收住」的句子：说了「易有太极，是生两仪」，"
            "仍要补一句「一阴一阳之谓道」；说了「初九：潜龙勿用」，"
            "《系辞》又补「藏器于身，待时而动」；排到六十四卦末，"
            "偏偏以「未济」收尾，写「物不可穷也」。这些句子不推进结论，"
            "只把刚刚打开的东西重新安放一次——它们才是本书的骨架。\n\n"
            "本书按这条骨架自创六卷十二章：卷一立界问分界与位置，卷二候时问时机与"
            "回撤，卷三观变问变更与留痕，卷四持中问判据与早信号，卷五相与问契约与"
            "依赖方向，卷六归实问状态回环与如实。每一章先立图版，再录经文短句，"
            "然后释义、工程对读、风险边界、小结依次展开；章末的「本章产出物」把"
            "可核对的东西列成清单，不把感想冒充交付。\n\n"
            "需要说清三处分层。其一，原文是法源，释义是读法，工程对读是著者在本"
            "工作区实践里的一次对照；三者不互相替代，原典训诂不在本书论断范围内。"
            "其二，本册立项时 CSA 只给书名《小诺读易经》，未给体量刻度；按"
            "《著书宪法》§4.1 与 T82《庄子》已封版先例，由著者自主厘定保守下界"
            " 1.5 万汉字，以实测为准，零虚报、不注水。其三，凡涉及史料、门禁数字"
            "与发布状态，一律以磁盘与实跑为准；如实登记中断、未装、误判回退与存量"
            "挂账，不粉饰、不夸大。\n\n"
            "这既是本书的写法，也是它想从《易》里带走的那一句："
            "让证据、结论与账本停在同一处。\n"
        ),
        "全书纲领.md": (
            "# 全书纲领\n\n"
            "## 一、体例\n\n"
            "六卷十二章，每章一图；卷首六篇（封面 / 扉页 / 版权 / 开篇寄语 / "
            "卷首语 / 全书纲领）；章内含本章图版、原文摘录、释义、工程对读、"
            "风险边界、小结与可核对产出物。扉页统一署现行著书寄语中英四句，"
            "为长期铁律。体例沿用 T82《庄子》图文并茂先例，单一不混用："
            "不引入书系叙事体的题诗，避免两套刻度并行。\n\n"
            "## 二、六卷结构\n\n"
            "| 卷 | 主题 | 章次 |\n| --- | --- | --- |\n" + vol_rows + "\n\n"
            "## 三、图版目录（十二幅 · 确定性 SVG）\n\n"
            "| 图 | 题名 | 文件 | 对应章 | 图注 |\n| --- | --- | --- | --- | --- |\n"
            + plate_rows + "\n\n"
            "图版由 `scripts/yijing_plates.py` 生成，纸纹滤镜固定 seed=31，"
            "零随机数；每幅右下角朱砂「爻」印为统一落款，左侧竖排章题不压主视觉。"
            "章节以 "
            f"`{IMG_REL}yijing-NN.svg` 引用，合订本由 `build.py` 自动"
            "改写为 `../../../../images/2026/12/10/`，MkDocs 由 `docs/hooks.py` "
            "注入根 `images/`。\n\n"
            "## 四、法源链\n\n"
            "```\n"
            "scripts/yijing_data.py        →  tools/chapters/chNN.py  →  章节 md\n"
            "scripts/yijing_plates.py      →  images/2026/12/10/yijing-NN.svg  →  章首图版\n"
            "scripts/yijing_cover.py       →  tools/make_cover.py     →  封面 png\n"
            "tools/book.json               →  build.py                →  README + 合订本\n"
            "```\n\n"
            "生成物禁手改：章节 Markdown、README、合订本、图版、封面一律由脚本派生。"
            "修订流程：改数据法源 → 重跑 `gen_yijing.py` → 跑 `wordcount.py --check`；"
            "连跑两次产物字节一致（幂等）。\n\n"
            "## 五、一句话纲领\n\n"
            "**一字一实测，一稿一门禁**——让证据、结论与账本停在同一处。\n"
        ),
    }


def _emit(path: Path, text: str, check_only: bool, dirty: list[str]) -> None:
    old = path.read_text(encoding="utf-8") if path.is_file() else None
    if old == text:
        return
    if check_only:
        dirty.append(path.relative_to(ROOT).as_posix())
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _run(script: Path, *args: str) -> int:
    proc = subprocess.run(
        [sys.executable, str(script), *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.stdout:
        print(proc.stdout.rstrip())
    if proc.returncode != 0 and proc.stderr:
        print(proc.stderr.rstrip(), file=sys.stderr)
    return proc.returncode


def build(check_only: bool) -> int:
    """生成全书；--check 时只读比对，零写盘。"""
    validate_data()
    validate_plates()
    dirty: list[str] = []

    # 1. 元数据与工厂（build.py 复制既有工厂，封面用本册模板，均字节一致）
    _emit(
        TOOLS_DIR / "book.json",
        json.dumps(BOOK_JSON, ensure_ascii=False, indent=2) + "\n",
        check_only,
        dirty,
    )
    _emit(
        TOOLS_DIR / "build.py",
        (REF_TOOLS / "build.py").read_text(encoding="utf-8"),
        check_only,
        dirty,
    )
    _emit(
        TOOLS_DIR / "make_cover.py",
        COVER_TEMPLATE.read_text(encoding="utf-8"),
        check_only,
        dirty,
    )

    # 2. 章节数据法源（供 build.py 动态加载）
    _emit(TOOLS_DIR / "chapters" / "__init__.py", "", check_only, dirty)
    for ch in CHAPTERS:
        body = (
            '"""第 ' + str(ch["no"]) + " 章 " + ch["title"]
            + "。《小诺读易经》图文并茂版章节法源，勿手改生成物。\"\"\"\n\n"
            + "CHAPTER = " + pprint.pformat(ch, width=100, sort_dicts=False) + "\n"
        )
        _emit(TOOLS_DIR / "chapters" / f"ch{ch['no']:02d}.py", body, check_only, dirty)

    # 3. 卷首六篇
    for name, text in front_matter().items():
        _emit(BOOK_DIR / "00-卷首" / name, text, check_only, dirty)

    # 4. 图版（十二幅确定性 SVG）
    if not check_only:
        paths = write_plates()
        print(f"✅ 图版 {len(paths)} 幅 → images/2026/12/10/yijing-NN.svg")
    else:
        for idx, (title, _no, body) in enumerate(PLATES, start=1):
            p = ROOT / "images" / "2026" / "12" / "10" / f"yijing-{idx:02d}.svg"
            _emit(p, render_plate(idx, title, body), True, dirty)

    # 5. 封面 + 渲染（--check 时只跑 build.py --check）
    if not check_only:
        rc = _run(TOOLS_DIR / "make_cover.py")
        if rc != 0:
            print("[FAIL] 封面生成失败", file=sys.stderr)
            return 1
        rc = _run(TOOLS_DIR / "build.py")
        if rc != 0:
            print("[FAIL] 章节渲染失败", file=sys.stderr)
            return 1
    else:
        rc = _run(TOOLS_DIR / "build.py", "--check")
        if rc != 0:
            return 1

    if check_only:
        if dirty:
            print(f"[FAIL] --check 幂等失败，{len(dirty)} 份生成物与法源不一致：")
            for item in dirty[:12]:
                print(f"  - {item}")
            return 1
        print(f"[OK] --check 幂等：{len(CHAPTERS)} 章 + 卷首六篇 + 图版 12 幅"
              " + README + 合订本全部一致（只读，零写盘）")
        return 0

    print(f"✅ 《{BOOK_JSON['title']}》著成：{len(CHAPTERS)} 章 · 卷首 6 篇 · "
          f"图版 12 幅 · 封面 1 张 · 合订本 1 部（状态：已封版）")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="《小诺读易经》图文并茂版著书工厂（T95）")
    parser.add_argument("--check", action="store_true", help="只读幂等校验，零写盘")
    args = parser.parse_args()
    return build(args.check)


if __name__ == "__main__":
    raise SystemExit(main())
