#!/usr/bin/env python3
"""出版社工具链公共内核（P2 收敛）：字数口径、目录口径、区域替换、封面路径。

来自三套历史脚本中逐字重复的公共逻辑，集中到唯一口径：
  · wordcount.py / build_book.py 的汉字正则与统计目录
  · gen_catalog.py / sync_metrics.py 的 CATALOG/ENTRIES 区域替换
  · gen_catalog.py / gen_cover_thumbs.py / check_site_links.py 的封面命名与站点根路径

约束：本模块只提供纯函数与只读常量，不改变任何既有脚本 CLI 行为；
书稿 tools/ 下生成器保持内联实现，以确保 gen_seriesNN --check 的模板/副本逐字一致。
"""

from __future__ import annotations

import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BOOKS_DIR = PROJECT_ROOT / "books"
ARTICLES_DIR = PROJECT_ROOT / "articles"
REPORT_FILE = PROJECT_ROOT / "reports" / "wordcount.json"
CATALOG_FILE = PROJECT_ROOT / "books" / "catalog.json"

HAN_RE = re.compile(r"[\u4e00-\u9fff]")
BOOK_ID_RE = re.compile(r"^book(\d{4})(\d{2})(\d{2})_\d+$")


def count_han(text: str) -> int:
    """汉字计数唯一口径：仅 `[\\u4e00-\\u9fff]`，不含标点、英文、数字与代码。"""
    return len(HAN_RE.findall(text))


def is_in_scope_dir(dir_name: str) -> bool:
    """纳入字数与合订本统计的目录：数字开头、含「附录」、或名为 inbox。"""
    return bool(dir_name) and (
        dir_name[0].isdigit() or "附录" in dir_name or dir_name.lower() == "inbox"
    )


def valid_dirs(book_dir: Path) -> list[Path]:
    """书稿目录下按统一口径过滤出的分卷目录（按名排序）。"""
    return sorted(d for d in book_dir.iterdir() if d.is_dir() and is_in_scope_dir(d.name))


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fmt_words(num: int) -> str:
    return f"{num:,}"


def cover_stem(book_id: str) -> str:
    """``book20261127_01`` → ``cover20261127_01``（全库唯一封面命名）。"""
    if not BOOK_ID_RE.match(book_id):
        raise ValueError(f"非法书号：{book_id}")
    return "cover" + book_id.removeprefix("book")


def site_cover_rel(book_id: str) -> str:
    """books/index.md 在站点根 /nova-book/ 下的封皮缩略图相对路径。"""
    m = BOOK_ID_RE.match(book_id)
    if not m:
        raise ValueError(f"非法书号：{book_id}")
    y, mo, d, num = m.group(1), m.group(2), m.group(3), book_id.split("_")[-1]
    return f"images/thumbs/{cover_stem(book_id)[:5]}{y}{mo}{d}_{num}.webp"


def region_pattern(name: str) -> re.Pattern[str]:
    """Markdown 标注区域 ``<!-- NAME:BEGIN --> ... <!-- NAME:END -->``。"""
    begin = f"<!-- {name}:BEGIN -->"
    end = f"<!-- {name}:END -->"
    return re.compile(rf"({re.escape(begin)}\n)(.*?)(\n{re.escape(end)})", re.DOTALL)


def replace_region(text: str, name: str, block: str) -> str:
    pattern = region_pattern(name)
    if not pattern.search(text):
        raise ValueError(f"missing {name} markers")
    return pattern.sub(lambda m: m.group(1) + block + m.group(3), text, count=1)
