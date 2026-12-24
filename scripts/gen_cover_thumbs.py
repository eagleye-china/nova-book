"""生成书目展示面用的封皮缩略图（102 部 WebP 小图）。

事实源：books/catalog.json 的书号 + images/YYYY/MM/DD/coverYYYYMMDD_NN.png。
产出：images/thumbs/coverYYYYMMDD_NN.webp（152×203，quality=82，method=6）。

用途：books/index.md 书名列用封皮代替纯书名文字，点击封皮进入阅读入口；
原图 1536×2048 共 22 MiB，全量直出会让书目页过重，缩略图共计约 0.5 MiB。

用法：
    python scripts/gen_cover_thumbs.py           # 生成/更新全部缩略图
    python scripts/gen_cover_thumbs.py --check   # 校验缩略图齐备且格式正确（不写入）

新文件须 ruff 全净（Nova 工作区铁律）。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "books" / "catalog.json"
THUMBS = ROOT / "images" / "thumbs"
THUMB_SIZE = (152, 203)
THUMB_QUALITY = 82
THUMB_METHOD = 6


def load_books() -> list[dict]:
    """读取书目单一事实源。"""
    with CATALOG.open(encoding="utf-8") as fh:
        return json.load(fh)["books"]


def cover_source(book: dict) -> Path:
    """由书号派生原封皮路径：bookYYYYMMDD_NN -> images/YYYY/MM/DD/coverYYYYMMDD_NN.png。"""
    book_id = book["id"]
    date = book_id[4:12]
    return ROOT / "images" / date[:4] / date[4:6] / date[6:8] / f"cover{date}_{book_id[13:]}.png"


def thumb_path(book: dict) -> Path:
    """由书号派生缩略图路径。"""
    book_id = book["id"]
    date = book_id[4:12]
    return THUMBS / f"cover{date}_{book_id[13:]}.webp"


def render(source: Path, dest: Path) -> None:
    """把原封皮等比缩到 THUMB_SIZE 并写 WebP。"""
    with Image.open(source) as im:
        thumb = im.convert("RGB")
        thumb.thumbnail(THUMB_SIZE, Image.Resampling.LANCZOS)
        thumb.save(dest, "WEBP", quality=THUMB_QUALITY, method=THUMB_METHOD)


def check_book(book: dict) -> str | None:
    """校验单部书原图与缩略图；返回错误说明或 None。"""
    source = cover_source(book)
    dest = thumb_path(book)
    if not source.is_file():
        return f"missing source cover: {source.relative_to(ROOT).as_posix()}"
    if not dest.is_file():
        return f"missing thumbnail: {dest.relative_to(ROOT).as_posix()}"
    with dest.open("rb") as fh:
        header = fh.read(12)
    if header[:4] != b"RIFF" or header[8:12] != b"WEBP":
        return f"invalid WebP thumbnail: {dest.relative_to(ROOT).as_posix()}"
    with Image.open(dest) as im:
        if im.format != "WEBP" or im.width > THUMB_SIZE[0] or im.height > THUMB_SIZE[1]:
            return f"unexpected thumbnail format/size: {dest.relative_to(ROOT).as_posix()}"
    return None


def main() -> int:
    """入口：写缩略图或校验齐备性。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify thumbnails; no writes")
    args = parser.parse_args()

    books = load_books()
    if args.check:
        errors = [err for book in books if (err := check_book(book)) is not None]
        for error in errors:
            print(f"ERROR {error}", file=sys.stderr)
        if errors:
            return 1
        print(f"cover thumbs: {len(books)}/{len(books)} OK")
        return 0

    THUMBS.mkdir(parents=True, exist_ok=True)
    written = 0
    for book in books:
        source = cover_source(book)
        if not source.is_file():
            print(f"ERROR missing source cover: {source.relative_to(ROOT).as_posix()}", file=sys.stderr)
            return 1
        dest = thumb_path(book)
        render(source, dest)
        written += 1
    total_kib = sum(thumb_path(book).stat().st_size for book in books) / 1024
    print(f"cover thumbs: {written} written / {total_kib:.1f} KiB total -> {THUMBS.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
