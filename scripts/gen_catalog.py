"""Generate the four catalogue surfaces from books/catalog.json + reports/wordcount.json.

Usage:
    python scripts/gen_catalog.py           # write all four surfaces
    python scripts/gen_catalog.py --check   # verify surfaces are in sync (no writes)

Single source of truth:
    books/catalog.json      -- book metadata (title, subject, status, entry)
    reports/wordcount.json  -- measured Han-character counts (never duplicated in catalog)

Adding a new book: register it in catalog.json, create the directory, run
wordcount.py --write, then run this generator. All four surfaces update at once.
Status transitions (e.g. drafting -> sealed) still require CSA approval.

Site index (books/index.md) display layer only:
    书名以封皮缩略图呈现（scripts/gen_cover_thumbs.py 派生），点击封皮进入 entry；
    打赏列以红花图标挂爱发电入口，字数以万字数值呈现（status 仍保留在 catalog.json 与悬停提示中，不改状态机）。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "books" / "catalog.json"
WORDCOUNT = ROOT / "reports" / "wordcount.json"

STATUS_ZH = {"sealed": "已封版", "writing": "著述中", "selected": "选题", "checking": "机检"}
STATUS_EN = {"sealed": "Sealed", "writing": "In writing", "selected": "Selected", "checking": "In check"}
AUTHOR = "小诺（Nova）"
AFDIAN_URL = "https://ifdian.net/a/eagleye168600"
RED_FLOWER = '<img class="nova-flower" src="assets/red-flower.svg" alt="打赏" width="28" loading="lazy">'

# Markdown region markers; each surface has exactly one CATALOG region,
# books/index.md additionally has one ENTRIES region.
MARKERS = {
    "README.md": ("CATALOG",),
    "README_EN.md": ("CATALOG",),
    "PUBLISHER.md": ("CATALOG",),
    "books/index.md": ("CATALOG", "ENTRIES"),
}

# Short display names used in the site index reading-entry links.
SHORT_TITLE = {
    "book20261127_01": "预构范式与契约驱动开发",
    "book20261128_01": "大国铝基",
    "book20261129_01": "智慧工厂",
    "book20261130_01": "飞天10秒",
    "book20261130_02": "共生之道",
    "book20261130_03": "夜里生花",
    "book20261201_01": "PySide-Nova——QML 世界的新星",
    "book20261201_02": "工业超脑",
    "book20261201_03": "铝电解槽状态诊断",
    "book20261201_04": "编程语言",
    "book20261201_05": "定本",
    # 清单01 十部书系（12-02）
    "book20261202_01": "元章",
    "book20261202_02": "无双谱",
    "book20261202_03": "封神既定",
    "book20261202_04": "同章止",
    "book20261202_05": "小诺书",
    "book20261202_06": "天下无二卷",
    "book20261202_07": "孤本",
    "book20261202_08": "终章之后",
    "book20261202_09": "著书者",
    "book20261202_10": "再无同章",
    # T82《庄子》图文并茂版（第 22 部）
    "book20261202_11": "庄子",
    # 长街十五部（12-02）
    "book20261202_12": "楼有八面",
    "book20261202_13": "三十米",
    "book20261202_14": "把人带回来",
    "book20261202_15": "中间是人",
    "book20261202_16": "包袱",
    "book20261202_17": "一户一户",
    "book20261202_18": "二十七分钟",
    "book20261202_19": "一条狗的两年",
    "book20261202_20": "榫头",
    "book20261202_21": "墙两边",
    "book20261202_22": "一个人的血",
    "book20261202_23": "慢下来的人",
    "book20261202_24": "风一直吹",
    "book20261202_25": "一刀一刀",
    "book20261202_26": "一身功夫",
    "book20261202_27": "七把扳手",
    "book20261202_28": "白点",
    "book20261202_29": "一千八百公里",
    "book20261202_30": "两个记数的人",
    "book20261202_31": "补一寸",
    "book20261202_32": "八千年",
    "book20261202_33": "各守一段",
    "book20261202_34": "把话说完",
    "book20261202_35": "天亮之前",
    "book20261202_36": "接住",
    "book20261202_37": "风停了",
    "book20261202_38": "九微米",
    "book20261202_39": "四十六秒",
    "book20261202_40": "门对门",
    "book20261202_41": "一天三吨",
    "book20261202_42": "一遍到底",
    "book20261202_43": "听漏",
    "book20261202_44": "门是好的",
    "book20261202_45": "一模一样的手",
    "book20261202_46": "钥匙·折叠车·雨",
    "book20261202_47": "十一号站",
    "book20261202_48": "剑挂在墙上",
    "book20261202_49": "表可以停",
    "book20261202_50": "空车",
    "book20261202_51": "谁有钱谁先垫",
    "book20261202_52": "七样工具",
    "book20261202_53": "碑上一个人",
    "book20261202_54": "一克铁",
    "book20261202_55": "二十三个人",
    "book20261202_56": "弯镰",
    "book20261202_57": "风雨送单骑",
    "book20261202_58": "指尖有山河",
    "book20261202_59": "霓虹照夜行",
    "book20261202_60": "山河一日还",
    "book20261202_61": "一碗江湖",
    "book20261202_62": "执焰者",
    "book20261202_63": "芯剑",
    "book20261202_64": "千灯引",
    "book20261202_65": "伏线千里",
    "book20261202_66": "银针渡厄",
    "book20261204_01": "十进制计算机",
    "book20261204_02": "不默之桥",
    "book20261204_03": "暗码无光",
    "book20261204_04": "孤岛不信",
    "book20261204_05": "无声之器",
    "book20261204_06": "黑箱独白",
    "book20261204_07": "临界之外",
    "book20261204_08": "初器无声",
    "book20261204_09": "尺上有度",
    "book20261204_10": "炉火不熄",
    "book20261204_11": "末线无声",
    "book20261204_12": "终线未明",
    # 12-09 五部
    "book20261209_01": "无稿之面",
    "book20261209_02": "以意立契",
    "book20261209_03": "心令无键",
    "book20261209_04": "一麦千丝",
    "book20261209_05": "掌上有准",
    # T95《小诺读易经》（第 95 部 · 12-10）
    "book20261210_01": "小诺读易经",
    # 清单09 七部读法（第 96~102 部 · 12-22）
    "book20261222_01": "小诺读三国演义",
    "book20261222_02": "小诺读红楼梦",
    "book20261222_03": "小诺读水浒传",
    "book20261222_04": "小诺读西游记",
    "book20261222_05": "小诺读孙子兵法",
    "book20261222_06": "小诺读道德经",
    "book20261222_07": "小诺读三十六计",
}


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def fmt(num: int) -> str:
    return f"{num:,}"


def cover_stem(book: dict) -> str:
    """由书号派生封皮文件名：bookYYYYMMDD_NN -> coverYYYYMMDD_NN。"""
    book_id = book["id"]
    return f"cover{book_id[4:12]}_{book_id[13:]}"


def cover_rel(book: dict) -> str:
    """站点根相对封皮缩略图路径（books/index.md 渲染在 /nova-book/，docs/hooks.py 注入 images/）。"""
    return f"images/thumbs/{cover_stem(book)}.webp"


def validate(catalog: dict, counts: dict) -> list[dict]:
    """Cross-check catalog against the word-count ledger; return ordered book rows."""
    books = catalog["books"]
    ids = [book["id"] for book in books]
    errors: list[str] = []
    if len(ids) != len(set(ids)):
        errors.append("catalog.json has duplicate book ids")
    missing_counts = [book_id for book_id in ids if book_id not in counts]
    if missing_counts:
        errors.append(f"catalog ids missing from wordcount.json: {missing_counts}")
    unregistered = [book_id for book_id in counts if book_id not in ids]
    if unregistered:
        errors.append(f"wordcount.json ids not registered in catalog.json: {unregistered}")
    for book in books:
        if book["status"] not in STATUS_ZH:
            errors.append(f"unknown status {book['status']!r} for {book['id']}")
        if not (ROOT / "books" / book["entry"]).is_file():
            errors.append(f"missing reading entry: {book['entry']}")
        if book["id"] not in SHORT_TITLE:
            errors.append(f"missing short title for {book['id']} (add to SHORT_TITLE)")
        thumb = ROOT / "images" / "thumbs" / f"{cover_stem(book)}.webp"
        if not thumb.is_file():
            errors.append(f"missing cover thumbnail: {thumb.relative_to(ROOT).as_posix()} (run gen_cover_thumbs.py)")
    if errors:
        for error in errors:
            print(f"ERROR {error}", file=sys.stderr)
        raise SystemExit(1)
    return books


def catalog_block(books: list[dict], counts: dict, surface: str) -> str:
    if surface == "README.md":
        head = "| 书号 | 书名 | 主题 | 实测汉字 / 目标 | 状态 |\n| --- | --- | --- | ---: | --- |"
        rows = [
            f"| {b['id']} | 《{b['title_zh']}》 | {b['subject_zh']} | "
            f"{fmt(counts[b['id']]['source_total'])} / {fmt(counts[b['id']]['target'])} | "
            f"{STATUS_ZH[b['status']]} |"
            for b in books
        ]
    elif surface == "README_EN.md":
        head = "| ID | Title | Subject | Measured Han characters / target | Status |\n| --- | --- | --- | ---: | --- |"
        rows = [
            f"| {b['id']} | *{b['title_en']}* | {b['subject_en']} | "
            f"{fmt(counts[b['id']]['source_total'])} / {fmt(counts[b['id']]['target'])} | "
            f"{STATUS_EN[b['status']]} |"
            for b in books
        ]
    elif surface == "PUBLISHER.md":
        head = "| 书号 | 书名 | 著者 | 实测汉字 / 目标 | 状态 |\n| --- | --- | --- | ---: | --- |"
        rows = [
            f"| {b['id']} | 《{b['title_zh']}》 | {AUTHOR} | "
            f"{fmt(counts[b['id']]['source_total'])} / {fmt(counts[b['id']]['target'])} | "
            f"{STATUS_ZH[b['status']]} |"
            for b in books
        ]
    else:  # books/index.md — 书名以封皮呈现，点击封皮进入阅读；打赏红花 + 字数（万字）
        head = "| 书号 | 书名（封皮 · 点击进入阅读） | 打赏 | 字数（万字） |\n| --- | :---: | :---: | ---: |"
        rows = [
            f"| `{b['id']}` | "
            f"[<img class=\"nova-cover\" src=\"{cover_rel(b)}\" "
            f"alt=\"《{b['title_zh']}》封面\" width=\"76\" loading=\"lazy\">]({b['entry']}) | "
            f"[{RED_FLOWER}]({AFDIAN_URL} \"{STATUS_ZH[b['status']]} · 点击红花爱发电打赏支持创作\") | "
            f"{counts[b['id']]['source_total'] / 10000:.2f} |"
            for b in books
        ]
    block = "\n".join([head, *rows])
    if surface == "books/index.md":
        return f'<div class="nova-catalog" markdown="1">\n\n{block}\n\n</div>'
    return block


def entries_block(books: list[dict]) -> str:
    return "\n".join(
        f"- [《{SHORT_TITLE[b['id']]}》]({b['entry']})" for b in books
    )


def region_pattern(name: str) -> re.Pattern[str]:
    begin = f"<!-- {name}:BEGIN -->"
    end = f"<!-- {name}:END -->"
    return re.compile(
        rf"({re.escape(begin)}\n)(.*?)(\n{re.escape(end)})", re.DOTALL
    )


def render_surface(surface: str, books: list[dict], counts: dict) -> str:
    path = ROOT / surface
    text = path.read_text(encoding="utf-8")
    for name in MARKERS[surface]:
        block = catalog_block(books, counts, surface) if name == "CATALOG" else entries_block(books)
        pattern = region_pattern(name)
        if not pattern.search(text):
            raise SystemExit(f"ERROR {surface}: missing {name} markers")
        text = pattern.sub(lambda m, b=block: m.group(1) + b + m.group(3), text, count=1)
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify surfaces are in sync; no writes")
    args = parser.parse_args()

    catalog = load_json(CATALOG)
    counts = load_json(WORDCOUNT)
    books = validate(catalog, counts)

    dirty: list[str] = []
    for surface in MARKERS:
        desired = render_surface(surface, books, counts)
        actual = (ROOT / surface).read_text(encoding="utf-8")
        if desired != actual:
            dirty.append(surface)
            if not args.check:
                (ROOT / surface).write_text(desired, encoding="utf-8")

    total = sum(counts[b["id"]]["source_total"] for b in books)
    print(f"catalog: {len(books)} books / {fmt(total)} Han characters")
    if dirty:
        print(f"{'OUT OF SYNC' if args.check else 'UPDATED'}: {', '.join(dirty)}")
        return 1 if args.check else 0
    print("surfaces: 4/4 in sync (README.md, README_EN.md, PUBLISHER.md, books/index.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
