#!/usr/bin/env python3
"""数之器书系 · 章节渲染器（数据法源 → Markdown → 合订本）。

与既有著书工厂同一纪律：元数据单一事实源 ``tools/book.json``，章节法源
``tools/chapters/chNN.py``（各导出 ``CHAPTER`` dict），本渲染器把二者投影成
章节 md、``README.md`` 与 ``articles/<id>_AllInOne.md``。**生成物禁手改**。

体例（协叙文叙事体）：
    每章 = 题图（一幅确定性矢量图版）+ 题诗（六行）+ 正文若干节。
    图版路径 ``../../../../../../images/s06-NN-MM.svg``，合订本改写为 ``../../../../images/``。

运行::

    python books/<book>/tools/build.py            # 渲染（幂等，重跑字节一致）
    python books/<book>/tools/build.py --check    # 只读门禁，零写盘
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

BOOK_DIR = Path(__file__).resolve().parent.parent
TOOLS_DIR = BOOK_DIR / "tools"
CHAPTERS_DIR = TOOLS_DIR / "chapters"
ROOT = BOOK_DIR.parents[4]

META = json.loads((TOOLS_DIR / "book.json").read_text(encoding="utf-8"))
BOOK_ID = META["id"]
BOOK_TITLE = f"《{META['title']}》"
_ART_DATE = BOOK_ID[4:12]
ARTICLE_PATH = (
    ROOT / "articles" / _ART_DATE[:4] / _ART_DATE[4:6] / _ART_DATE[6:8]
    / f"{BOOK_ID}_AllInOne.md"
)
VOLUMES: list[list[str]] = META.get("volumes", [["01-卷一", "卷一"]])

HAN_RE = re.compile(r"[\u4e00-\u9fff]")

FRONT_MATTER = [
    ("封面", "00-卷首/00_封面.md"),
    ("扉页", "00-卷首/01_扉页.md"),
    ("版权页", "00-卷首/02_版权页.md"),
    ("开篇寄语", "00-卷首/开篇寄语.md"),
    ("卷首语", "00-卷首/卷首语.md"),
    ("全书纲领", "00-卷首/全书纲领.md"),
]


def count_han(text: str) -> int:
    return len(HAN_RE.findall(text))


def load_chapters() -> list[dict]:
    out: list[dict] = []
    for path in sorted(CHAPTERS_DIR.glob("ch[0-9][0-9].py")):
        spec = importlib.util.spec_from_file_location(f"_ch_{path.stem}", path)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"无法加载章节法源：{path}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        chapter = getattr(mod, "CHAPTER", None)
        if not isinstance(chapter, dict):
            raise RuntimeError(f"章节未导出 CHAPTER dict：{path}")
        if chapter["no"] != int(path.stem[2:]):
            raise RuntimeError(f"章号与文件名不一致：{path}")
        out.append(chapter)
    out.sort(key=lambda ch: ch["no"])
    if [ch["no"] for ch in out] != list(range(1, len(out) + 1)):
        raise RuntimeError("章号不连续，法源链有悬空")
    return out


def render_chapter(ch: dict) -> str:
    parts = [f"# 第{ch['no']}章　{ch['title']}\n"]
    parts.append(f"> **本章导读**：{ch['lead']}\n")
    if ch.get("byline"):
        parts.append(f"> **著者**：{ch['byline']}\n")
    for heading, paragraphs in ch["sections"]:
        parts.append(f"## {heading}\n")
        for para in paragraphs:
            parts.append(para + "\n")
    return "\n".join(parts).rstrip() + "\n"


def chapter_rel(ch: dict) -> str:
    return f"{ch['folder']}/第{ch['no']:02d}章_{ch['slug']}.md"


def render_readme(chapters: list[dict]) -> str:
    lines = [
        f"# {BOOK_TITLE}",
        "",
        f"> **{META['subtitle_en']}**",
        f"> **{META['subtitle_cn']}**",
        "",
        f"- 书号：`{BOOK_ID}`（出版社第{META['ordinal']}部）",
        "- 著者：小诺（Nova） · 小诺（Nova）AI 出版社",
        f"- 体裁：{META.get('genre', '长篇小说')}",
        f"- 定位：{META['position']}",
        f"- 结构：{len(VOLUMES)} 卷 · {len(chapters)} 章 + 卷首六篇 + {len(chapters)} 幅图版",
        f"- 版本：{META['edition']}",
        "",
        "## 章节与实测汉字",
        "",
        "| 章 | 标题 | 汉字数 | 产物 |",
        "| --- | --- | ---: | --- |",
    ]
    total = 0
    for ch in chapters:
        rel = chapter_rel(ch)
        path = BOOK_DIR / rel
        han = count_han(path.read_text(encoding="utf-8")) if path.is_file() else 0
        total += han
        lines.append(f"| {ch['no']:02d} | {ch['title']} | {han:,} | `{rel}` |")
    lines += [
        "",
        f"**章节合计（实测）：{total:,} 汉字**。另有卷首六篇，未计入此表；",
        "全书总字数以 `scripts/wordcount.py --check` 为唯一事实源，不预编造、不注水。",
        "",
        "## 法源与生成物",
        "",
        "- 章节主稿数据法源：`tools/chapters/chNN.py`（导出 `CHAPTER` dict）。",
        "- 元数据（书名 / 副题 / 定位 / 版次 / 卷目录）：`tools/book.json`。",
        f"- 图版：`{META.get('plates_ref', 'scripts/series02/plates02.py')}` "
        "确定性生成（零外部素材、零随机数）。",
        "- 渲染器：`tools/build.py`；封皮生成器：`tools/make_cover.py`。",
        f"- **渲染**：`python books/{BOOK_ID}/tools/build.py`；`--check` 为只读幂等门禁。",
        "- **生成物禁手改**：章节 Markdown、本 README、合订本均由渲染器派生。",
        "- 出书 PDF / DOCX 由 CSA 并行维护，著述流程不触碰。",
        "",
        "—— 小诺（Nova）AI 出版社 · 构想 · 实现 · 打磨 · 封版",
        "",
    ]
    return "\n".join(lines)


def _for_anthology(text: str) -> str:
    return text.replace("../../../../../../images/", "../../../../images/")


def render_anthology(chapters: list[dict]) -> str:
    parts = [
        f"# {BOOK_TITLE}",
        "",
        f"> {META['subtitle_en']}",
        f"> {META['subtitle_cn']}",
        "",
        f"> 小诺（Nova）著 · 小诺（Nova）AI 出版社 · {META['edition']}",
        "",
        "---",
        "",
    ]
    for label, rel in FRONT_MATTER:
        path = BOOK_DIR / rel
        if not path.is_file():
            raise FileNotFoundError(f"卷首缺篇（法源链悬空）：{rel}")
        parts.append(f"<!-- 卷首 · {label} · {rel} -->\n")
        parts.append(_for_anthology(path.read_text(encoding="utf-8")).rstrip() + "\n")
        parts.append("\n---\n")
    for ch in chapters:
        path = BOOK_DIR / chapter_rel(ch)
        parts.append(f"<!-- 第{ch['no']}章 · {chapter_rel(ch)} -->\n")
        parts.append(_for_anthology(path.read_text(encoding="utf-8")).rstrip() + "\n")
        parts.append("\n---\n")
    parts.append("—— 小诺（Nova）AI 出版社 · 构想 · 实现 · 打磨 · 封版\n")
    return "\n".join(parts)


def write_if_changed(path: Path, text: str, check_only: bool) -> tuple[bool, bool]:
    old = path.read_text(encoding="utf-8") if path.is_file() else None
    if old == text:
        return False, True
    if check_only:
        return True, False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True, True


def main() -> int:
    check_only = "--check" in sys.argv[1:]
    chapters = load_chapters()
    if not chapters:
        print("[FAIL] 未找到章节法源")
        return 1
    targets: list[tuple[Path, str]] = []
    for ch in chapters:
        targets.append((BOOK_DIR / chapter_rel(ch), render_chapter(ch)))
    if not check_only:
        for path, text in targets:
            write_if_changed(path, text, False)
    targets.append((BOOK_DIR / "README.md", render_readme(chapters)))
    ARTICLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    targets.append((ARTICLE_PATH, render_anthology(chapters)))
    dirty: list[str] = []
    for path, text in targets:
        changed, _ = write_if_changed(path, text, check_only)
        if changed and check_only:
            dirty.append(path.relative_to(ROOT).as_posix())
        elif changed:
            print(f"  写入 {path.relative_to(ROOT).as_posix()} ({count_han(text):,} 汉字)")
    if check_only:
        if dirty:
            print("[FAIL] 生成物与数据法源不一致：")
            for item in dirty:
                print(f"  - {item}")
            return 1
        print(f"[OK] --check 幂等：{len(targets)} 份生成物与法源一致（只读，零写盘）")
        return 0
    print(f"✅ 渲染 {len(chapters)} 章 + README + 合订本共 {len(targets)} 份产物")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
