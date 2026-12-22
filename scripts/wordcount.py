#!/usr/bin/env python3
"""七书汉字数统一机检（唯一事实源，禁止虚报）。

口径（与 books/2026/11/28/book20261128_01/tools/WRITING_SPEC.md、README.md 既有统计一致）：
  - 汉字 = 正则 [\\u4e00-\\u9fff] 命中数，不含标点、英文、数字与代码。
  - 统计对象为「分卷源 md」；合订本 articles/YYYY/MM/DD/<book>_AllInOne.md 单列，不重复累加。
  - 纳入目录：目录名首字符为数字、或含「附录」、或名为 inbox 的目录（与
    scripts/build_book.py 的 valid_dirs 及 tools/build.py 的成书统计口径对齐）。
目标：book20261127_01 >= 50,000；book20261128_01 >= 700,000；book20261129_01 >= 100,000；
      book20261130_01 >= 65,000；book20261130_02 >= 65,000；
      book20261130_03《夜里生花》>= 40,000（CSA 11-30 零约束授权「数量、书名不限」，
      著者自主厘定四卷十二章；门槛为保守下界，篇幅以实测为准，零虚报零注水、不预先编数）；
      book20261201_01《PySide-Nova——QML 世界的新星》>= 30,000（CSA 12-01 明示著书，
      六卷十二章 + 卷首六篇；门槛同为保守下界，第 7~12 章续写中，实测为准）。
原则：终版以实测为准，不虚报、不注水、不以字符数冒充字数。

用法：
  python scripts/wordcount.py                 # 打印实测报告
  python scripts/wordcount.py --write        # 落盘 reports/wordcount.json
  python scripts/wordcount.py --check        # 校验账本与实盘一致（防虚报）
  python scripts/wordcount.py --target all   # 严格达标门禁（未达标 exit 1）
"""
import argparse
import json
import re
import sys
from pathlib import Path

import book_paths as bp

ROOT = Path(__file__).resolve().parent.parent
BOOKS_DIR = ROOT / "books"
ARTICLES_DIR = ROOT / "articles"
REPORT_FILE = ROOT / "reports" / "wordcount.json"

HAN_RE = re.compile(r"[\u4e00-\u9fff]")
TARGETS = {
    "book20261127_01": 50_000,
    "book20261128_01": 700_000,
    "book20261129_01": 100_000,
    "book20261130_01": 65_000,
    "book20261130_02": 65_000,
    "book20261130_03": 40_000,
    "book20261201_01": 30_000,
    "book20261201_02": 24_000,
    "book20261201_03": 21_000,
    "book20261201_04": 17_000,
    "book20261201_05": 29_000,
    # 清单01 十部书系（12-02 · gen_series01.py 生成；每部实测约 2.4 万汉字）
    "book20261202_01": 20_000,
    "book20261202_02": 20_000,
    "book20261202_03": 20_000,
    "book20261202_04": 20_000,
    "book20261202_05": 20_000,
    "book20261202_06": 20_000,
    "book20261202_07": 20_000,
    "book20261202_08": 20_000,
    "book20261202_09": 20_000,
    "book20261202_10": 20_000,
    # 《庄子》图文并茂版（T82 · book20261202_11 · 实测 15,331 汉字，保守下界）
    "book20261202_11": 15_000,
    # 长街/山海/夜行十五部（12-02 · gen_series02.py 生成；门槛为保守下界，实测为准）
    "book20261202_12": 42000,
    "book20261202_13": 5200,
    "book20261202_14": 4800,
    "book20261202_15": 4300,
    "book20261202_16": 4100,
    "book20261202_17": 4800,
    "book20261202_18": 3400,
    "book20261202_19": 3100,
    "book20261202_20": 3300,
    "book20261202_21": 3100,
    "book20261202_22": 3200,
    "book20261202_23": 3100,
    "book20261202_24": 2600,
    "book20261202_25": 2400,
    "book20261202_26": 1900,
    "book20261202_27": 3400,
    "book20261202_28": 3100,
    "book20261202_29": 2200,
    "book20261202_30": 2000,
    "book20261202_31": 2100,
    "book20261202_32": 2100,
    "book20261202_33": 2600,
    "book20261202_34": 1900,
    "book20261202_35": 1900,
    "book20261202_36": 1900,
    "book20261202_37": 1800,
    "book20261202_38": 1900,
    "book20261202_39": 1400,
    "book20261202_40": 1700,
    "book20261202_41": 1300,
    "book20261202_42": 3160,
    "book20261202_43": 20500,
    "book20261202_44": 2360,
    "book20261202_45": 2360,
    "book20261202_46": 2100,
    "book20261202_47": 2380,
    "book20261202_48": 2080,
    "book20261202_49": 2000,
    "book20261202_50": 1530,
    "book20261202_51": 1560,
    "book20261202_52": 3870,
    "book20261202_53": 2200,
    "book20261202_54": 1540,
    "book20261202_55": 2090,
    "book20261202_56": 11100,
    "book20261202_57": 80000,
    "book20261202_58": 90000,
    "book20261202_59": 65000,
    "book20261202_60": 70000,
    "book20261202_61": 55000,
    "book20261202_62": 60000,
    "book20261202_63": 85000,
    "book20261202_64": 50000,
    "book20261202_65": 75000,
    "book20261202_66": 45000,
    # 数之器书系《十进制计算机》（CSA 2026-12-04 明示著书，六卷十二章 + 卷首六篇）
    "book20261204_01": 20_000,
    # 桌面工程书系《不默之桥》（CSA 2026-12-04 明示著书并封版，五卷十五章 + 卷首六篇）
    "book20261204_02": 20_000,
    # 夜行十部（CSA 2026-12-04 明示著书十部、每部 15 万字、一气呵成并封版）
    "book20261204_03": 150_000,
    "book20261204_04": 150_000,
    "book20261204_05": 150_000,
    "book20261204_06": 150_000,
    "book20261204_07": 150_000,
    "book20261204_08": 150_000,
    "book20261204_09": 150_000,
    "book20261204_10": 150_000,
    "book20261204_11": 150_000,
    "book20261204_12": 150_000,
    # 12-09 五部（技术三部 3 万 / 风物二部 15 万）
    "book20261209_01": 30_000,
    "book20261209_02": 30_000,
    "book20261209_03": 30_000,
    "book20261209_04": 150_000,
    "book20261209_05": 150_000,
    # 《小诺读易经》（CSA 2026-12-10 明示著书；六卷十二章 + 卷首六篇 + 十二幅图版。
    # CSA 只给书名、未给体量刻度，按宪法 §4.1 与 T82《庄子》先例自主厘定保守下界，
    # 实测为准、零虚报零注水；状态 writing，封版须 CSA 拍板）
    "book20261210_01": 15_000,
    # 清单09 七部读法（12-22 · gen_series09.py 生成；CSA 明示体量刻度为目标下限）
    "book20261222_01": 150_000,
    "book20261222_02": 150_000,
    "book20261222_03": 150_000,
    "book20261222_04": 150_000,
    "book20261222_05": 100_000,
    "book20261222_06": 100_000,
    "book20261222_07": 100_000,
}


def count_han(text: str) -> int:
    return len(HAN_RE.findall(text))


def _in_scope(d: Path) -> bool:
    name = d.name
    return bool(name) and (
        name[0].isdigit() or "附录" in name or name.lower() == "inbox"
    )


def source_files(book: str) -> list[Path]:
    root = bp.book_dir(ROOT, book)
    if not root.is_dir():
        return []
    out: list[Path] = []
    for d in sorted(p for p in root.iterdir() if p.is_dir() and _in_scope(p)):
        out.extend(sorted(d.glob("*.md")))
    return out


def merged_path(book: str) -> Path | None:
    p = bp.article_path(ROOT, book)
    return p if p.exists() else None


def snapshot() -> dict:
    data: dict = {}
    for book, target in TARGETS.items():
        files = []
        for p in source_files(book):
            files.append({
                "path": p.relative_to(ROOT).as_posix(),
                "han": count_han(p.read_text(encoding="utf-8")),
            })
        total = sum(f["han"] for f in files)
        merged = merged_path(book)
        data[book] = {
            "target": target,
            "source_total": total,
            "source_file_count": len(files),
            "gap": max(0, target - total),
            "reached": total >= target,
            "files": files,
            "merged": (
                {
                    "path": merged.relative_to(ROOT).as_posix(),
                    "han": count_han(merged.read_text(encoding="utf-8")),
                }
                if merged
                else None
            ),
        }
    return data


def print_report(data: dict) -> None:
    print("=" * 78)
    print("七书汉字数实测报告（口径：[\\u4e00-\\u9fff]，不含标点/英文/代码）")
    print("=" * 78)
    for book, info in data.items():
        print(f"\n[{book}]  目标 {info['target']:,} 汉字")
        print("-" * 78)
        for f in info["files"]:
            print(f"  {f['han']:>8,}  {f['path']}")
        print("-" * 78)
        merged = info["merged"]
        merged_txt = (
            f"{merged['han']:,} 汉字（{merged['path']}）" if merged else "无"
        )
        print(f"  分卷源合计 : {info['source_total']:,} 汉字 / {info['source_file_count']} 篇")
        print(f"  合订本     : {merged_txt}")
        print(f"  距目标缺口 : {info['gap']:,} 汉字")
        print(f"  达标状态   : {'PASS' if info['reached'] else 'IN PROGRESS'}")
    print("\n" + "=" * 78)


def main() -> int:
    parser = argparse.ArgumentParser(description="七书汉字数机检（唯一事实源）")
    parser.add_argument("--write", action="store_true", help="落盘 reports/wordcount.json")
    parser.add_argument("--check", action="store_true", help="校验账本与实盘一致")
    parser.add_argument(
        "--target", choices=["all", "book20261127_01", "book20261128_01", "book20261129_01", "book20261130_01", "book20261130_02", "book20261130_03", "book20261201_01", "book20261204_01", "book20261204_02", "book20261204_03", "book20261204_04", "book20261204_05", "book20261204_06", "book20261204_07", "book20261204_08", "book20261204_09", "book20261204_10", "book20261204_11", "book20261204_12", "book20261209_01", "book20261209_02", "book20261209_03", "book20261209_04", "book20261209_05", "book20261210_01", "book20261222_01", "book20261222_02", "book20261222_03", "book20261222_04", "book20261222_05", "book20261222_06", "book20261222_07"],
        help="严格达标门禁，未达标 exit 1",
    )
    args = parser.parse_args()

    data = snapshot()

    if args.write:
        REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
        REPORT_FILE.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"已写入 {REPORT_FILE.relative_to(ROOT).as_posix()}")

    if args.check:
        if not REPORT_FILE.exists():
            print(f"❌ 缺少账本 {REPORT_FILE}，请先执行 --write", file=sys.stderr)
            return 1
        recorded = json.loads(REPORT_FILE.read_text(encoding="utf-8"))
        if recorded != data:
            print("❌ 账本与实盘不一致（疑似虚报或漏统计），逐项差异：", file=sys.stderr)
            for book in TARGETS:
                if recorded.get(book) != data.get(book):
                    r = recorded.get(book, {})
                    a = data.get(book, {})
                    print(
                        f"  {book}: 账本 source_total={r.get('source_total')} "
                        f"实盘={a.get('source_total')}；"
                        f"账本 merged={r.get('merged')} 实盘={a.get('merged')}；"
                        f"文件清单一致={r.get('files') == a.get('files')}",
                        file=sys.stderr,
                    )
            return 1
        print("✅ 账本与实盘逐项一致（零虚报）")
        return 0

    print_report(data)

    if args.target:
        books = list(TARGETS) if args.target == "all" else [args.target]
        failed = [b for b in books if not data[b]["reached"]]
        if failed:
            for b in failed:
                print(
                    f"❌ {b} 未达标：{data[b]['source_total']:,} / "
                    f"{data[b]['target']:,}，缺 {data[b]['gap']:,} 汉字",
                    file=sys.stderr,
                )
            return 1
        print(f"✅ {args.target} 达标")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
