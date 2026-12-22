"""书目日期分层路径 · 唯一口径（顶层 scripts 使用）。

书号形如 ``book<YYYYMMDD>_NN``，日期内嵌其中。``books/`` 与 ``articles/``
均按 ``YYYY/MM/DD/`` 分层；顶层结构文件（``catalog.json`` / ``index.md`` /
``about.md``、``cover.md`` / ``cover.tex``）留在各自根下，不参与分层。

相对深度口径（12-03 分层后）：
  · ``books/YYYY/MM/DD/<id>/<卷>/x.md`` → 仓库根需 6 层 ``../``
  · ``articles/YYYY/MM/DD/x.md``        → 仓库根需 4 层 ``../``

书稿 ``tools/`` 下的生成物副本不依赖本模块（自带等价内联实现），以保证
``gen_series*.py --check`` 的模板／副本逐字一致。
"""

from __future__ import annotations

import re
from pathlib import Path

DATE_RE = re.compile(r"^book(\d{4})(\d{2})(\d{2})_\d+$")

IMG_PREFIX_BOOKS = "../../../../../../"
IMG_PREFIX_ARTICLES = "../../../../"


def date_parts(book_id: str) -> tuple[str, str, str]:
    """从书号解析 ``(YYYY, MM, DD)``。"""
    m = DATE_RE.match(book_id)
    if not m:
        raise ValueError(f"非法书号（无法解析日期）：{book_id}")
    return m.group(1), m.group(2), m.group(3)


def date_rel(book_id: str) -> str:
    """``book20261202_57`` → ``2026/12/02``。"""
    y, mo, d = date_parts(book_id)
    return f"{y}/{mo}/{d}"


def cover_name(book_id: str) -> str:
    """``book20261202_57`` → ``cover20261202_57.png``（全库唯一封面命名）。"""
    date_parts(book_id)
    return "cover" + book_id.removeprefix("book") + ".png"


def book_dir(root: Path, book_id: str) -> Path:
    """书稿目录：``<root>/books/YYYY/MM/DD/<id>``。"""
    return root / "books" / date_rel(book_id) / book_id


def article_dir(root: Path, book_id: str) -> Path:
    """合订本所在日期目录：``<root>/articles/YYYY/MM/DD``。"""
    return root / "articles" / date_rel(book_id)


def article_path(root: Path, book_id: str) -> Path:
    """合订本：``<root>/articles/YYYY/MM/DD/<id>_AllInOne.md``。"""
    return article_dir(root, book_id) / f"{book_id}_AllInOne.md"


def list_book_dirs(root: Path) -> list[Path]:
    """递归列出全部书稿目录（按书号排序），跳过顶层结构文件。"""
    return sorted(
        p for p in (root / "books").rglob("book*")
        if p.is_dir() and DATE_RE.match(p.name)
    )


# ---------------------------------------------------------------------------
# 图片资产归档（12-03 与 books/、articles/ 同口径）
#   · 封面统一 cover<YYYYMMDD>_NN.png（书号 book→cover）→ 名字内嵌日期
#   · 书系章图 s02~s06-XX-YY.svg、庄子图版 zhuangzi-NN.svg → 全部属 2026/12/02
#   · gallery/ 画廊截图 → 第七部技术专著 book20261201_01，属 2026/12/01
#   · 《小诺读易经》图版 yijing-NN.svg → 第 95 部 book20261210_01，属 2026/12/10
# ---------------------------------------------------------------------------
COVER_RE = re.compile(r"cover(\d{8})_\d+")
PLATE_RE = re.compile(r"s0[2-6]-\d{2}-\d{2}\.svg|zhuangzi-\d{2}\.svg")
PLATE_RE_07 = re.compile(r"s07-\d{2}-\d{2}\.svg")
PLATE_RE_08 = re.compile(r"s08-\d{2}-\d{2}\.svg")
PLATE_RE_09 = re.compile(r"s09-\d{2}-\d{2}\.svg")
PLATE_RE_10 = re.compile(r"yijing-\d{2}\.svg")
GALLERY_DATE = "2026/12/01"
PLATE_DATE = "2026/12/02"
PLATE_DATE_07 = "2026/12/04"
PLATE_DATE_08 = "2026/12/09"
PLATE_DATE_09 = "2026/12/22"
PLATE_DATE_10 = "2026/12/10"


def image_date(name: str) -> str:
    """从图片名推导归档日期 ``YYYY/MM/DD``；gallery 与书系图版有固定归属。"""
    first = name.split("/")[0]
    if first == "gallery":
        return GALLERY_DATE
    m = COVER_RE.search(name)
    if m:
        d = m.group(1)
        return f"{d[:4]}/{d[4:6]}/{d[6:8]}"
    if PLATE_RE.fullmatch(name):
        return PLATE_DATE
    if PLATE_RE_07.fullmatch(name):
        return PLATE_DATE_07
    if PLATE_RE_08.fullmatch(name):
        return PLATE_DATE_08
    if PLATE_RE_09.fullmatch(name):
        return PLATE_DATE_09
    if PLATE_RE_10.fullmatch(name):
        return PLATE_DATE_10
    raise ValueError(f"无法推导图片归档日期：{name}")


def image_rel(name: str) -> str:
    """图片在 ``images/`` 下的归档相对路径：``YYYY/MM/DD/<name>``。"""
    return f"{image_date(name)}/{name}"


def image_dir(root: Path, name: str) -> Path:
    """图片归档后的绝对路径：``<root>/images/YYYY/MM/DD/<name>``。"""
    return root / "images" / image_rel(name)
