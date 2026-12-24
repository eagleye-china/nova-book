# scripts/md_checker.py
import argparse
import sys
import time
from pathlib import Path

import book_paths as bp

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr.encoding != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BOOKS_DIR = PROJECT_ROOT / "books"

C_GREEN = "\033[92m"
C_RED = "\033[91m"
C_YELLOW = "\033[93m"
C_CYAN = "\033[96m"
C_MAGENTA = "\033[95m"
C_RESET = "\033[0m"


def format_words(count):
    if count >= 10000:
        return f"{count / 10000:.1f} 万字"
    elif count >= 1000:
        return f"{count / 1000:.1f} 千字"
    return f"{count} 字"


# 早期三本封版书的 0 字 `02_版权页.md` 重复占位登记（逐本注明版权事实所在）。
# 封版四锁「字数锁定」下既不回填（会改字数账本）、也不删除（会改封版文件树），
# 故工具层将其定性为「历史重复占位」而非「空壳」，并单独计数如实披露。
LEGACY_COPYRIGHT_PLACEHOLDERS = {
    "book20261127_01": "卷首已有 版权页.md（完整署名与 MIT 许可）",
    "book20261128_01": "生成物书稿，署名与许可见 PROGRESS.md / README.md",
    "book20261129_01": "卷首已有 版权页.md（完整版权页）",
}


def _is_legacy_duplicate_copyright(book_id, md_file, word_count) -> bool:
    return (
        book_id in LEGACY_COPYRIGHT_PLACEHOLDERS
        and md_file.name == "02_版权页.md"
        and word_count < 50
    )


def scan_single_book(book_id, verbose=True):
    target_dir = bp.book_dir(PROJECT_ROOT, book_id)
    if not target_dir.exists():
        return None

    total_files = 0
    empty_files = 0
    placeholders = 0
    total_words = 0

    valid_dirs = [
        d for d in target_dir.iterdir() if d.is_dir() and (d.name[0].isdigit() or "附录" in d.name)
    ]

    for path in sorted(valid_dirs):
        for md_file in path.glob("*.md"):
            total_files += 1
            content = md_file.read_text(encoding="utf-8")
            word_count = len(content.replace(" ", "").replace("\n", "").replace("\t", ""))
            total_words += word_count

            if word_count < 50 or "<!-- 正文内容从这里开始 -->" in content:
                if _is_legacy_duplicate_copyright(book_id, md_file, word_count):
                    placeholders += 1
                    if verbose:
                        print(
                            f"  {C_YELLOW}[占位]{C_RESET} {md_file.relative_to(target_dir)}"
                            f"（{LEGACY_COPYRIGHT_PLACEHOLDERS[book_id]}，封版不回改）"
                        )
                else:
                    empty_files += 1
                    if verbose:
                        status = f"{C_RED}[空壳]{C_RESET}"
                        print(f"  {status} {md_file.relative_to(target_dir)}")
            else:
                if verbose:
                    status = f"{C_GREEN}[完成]{C_RESET}"
                    print(
                        f"  {status} {md_file.relative_to(target_dir)} ({format_words(word_count)})"
                    )

    est_pages = max(1, round(total_words / 650))
    return {
        "id": book_id,
        "files": total_files,
        "empty": empty_files,
        "placeholders": placeholders,
        "words": total_words,
        "pages": est_pages,
    }


def scan_all_books():
    print(f"{C_CYAN}🔍 正在全量扫描 books 仓库...{C_RESET}\n")
    books = sorted(
        [d.name for d in bp.list_book_dirs(PROJECT_ROOT)]
    )

    if not books:
        print(f"{C_RED}未找到任何书籍。{C_RESET}")
        return

    total_words_all = 0
    total_pages_all = 0
    total_files_all = 0
    total_empty_all = 0
    total_placeholder_all = 0

    # 打印漂亮的表头
    print(f"  {'书名':<15} | {'字数':<10} | {'预估页数':<8} | {'文件数':<6} | {'空壳数':<6}")
    print(f"{C_CYAN}{'-' * 65}{C_RESET}")

    for b in books:
        s = scan_single_book(b, verbose=False)
        if s:
            total_words_all += s["words"]
            total_pages_all += s["pages"]
            total_files_all += s["files"]
            total_empty_all += s["empty"]
            total_placeholder_all += s["placeholders"]

            empty_color = C_RED if s["empty"] > 0 else C_GREEN
            print(
                f"  {C_MAGENTA}{s['id']:<15}{C_RESET} | {C_YELLOW}{format_words(s['words']):<10}{C_RESET} | {str(s['pages']).rjust(4):<8} | {str(s['files']).rjust(4):<6} | {empty_color}{str(s['empty']):<6}{C_RESET}"
            )

    print(f"{C_CYAN}{'-' * 65}{C_RESET}")
    tail = f"{C_RED}{total_empty_all} 个空壳{C_RESET}"
    if total_placeholder_all:
        tail += f" · {C_YELLOW}{total_placeholder_all} 处历史重复版权页占位（已有版权页，封版不回改）{C_RESET}"
    print(
        f"  {C_GREEN}【总计】{C_RESET} {len(books)} 本书 | {C_YELLOW}{format_words(total_words_all)}{C_RESET} | 约 {total_pages_all} 页 | {total_files_all} 个文件 | {tail}\n"
    )


def interactive_scan():
    print(f"{C_CYAN}🔍 正在扫描 books 仓库...{C_RESET}\n")
    books = sorted(
        [d.name for d in bp.list_book_dirs(PROJECT_ROOT)]
    )

    if not books:
        print(f"{C_RED}未找到任何书籍。{C_RESET}")
        return

    for i, b in enumerate(books):
        print(f"  [{i + 1}] {C_MAGENTA}{b}{C_RESET}")

    print(f"\n{C_YELLOW}👉 请输入序号查看详细扫描结果 (直接回车退出): {C_RESET}", end="")
    try:
        choice = input().strip()
        if not choice:
            return
        idx = int(choice) - 1
        if 0 <= idx < len(books):
            target = books[idx]
            print(f"\n{C_CYAN}[详细扫描] {target}...{C_RESET}")
            scan_single_book(target, verbose=True)
        else:
            print(f"{C_RED}无效的序号。{C_RESET}")
    except ValueError:
        print(f"{C_RED}请输入数字。{C_RESET}")
    except KeyboardInterrupt:
        print()


def run_scan(book: str | None, scan_all: bool) -> None:
    """执行一次扫描，输出照常走 stdout（供 CLI 与 --gui 捕获共用）。"""
    if scan_all:
        scan_all_books()
    elif book:
        clean_book_id = Path(book).name
        print(f"{C_CYAN}[扫描] 开始扫描 [{clean_book_id}] 文档...{C_RESET}\n")
        t_start = time.perf_counter()
        res = scan_single_book(clean_book_id)
        scan_time = time.perf_counter() - t_start

        if res:
            print(f"\n{C_CYAN}[总结] 扫描完毕:{C_RESET}")
            print(f"  - 文件总数: {res['files']}")
            print(f"  - 全书总字数: {C_YELLOW}{format_words(res['words'])}{C_RESET}")
            print(f"  - 预估页数: {C_YELLOW}约 {res['pages']} 页{C_RESET}")
            print(f"  - 扫描耗时: {scan_time:.3f} 秒\n")
    else:
        interactive_scan()


def _launch_report_gui(raw_output: str, book: str | None, scan_all: bool,
                       gui_timeout: int) -> int:
    """把捕获的扫描输出转成 Markdown，弹出 NovaCard + NovaMarkdown 报表窗口。

    按需加载 build_book_viewer：CLI 路径不引入 PySide6 / pyside_nova 依赖。
    """
    import importlib.util

    viewer_main = Path(__file__).resolve().parent / "build_book_viewer" / "main.py"
    spec = importlib.util.spec_from_file_location("build_book_viewer_main", viewer_main)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    source = "scripts/md_checker.py"
    if scan_all:
        source += " --all"
    elif book:
        source += f" --book {Path(book).name}"

    md = mod.console_to_markdown(raw_output, source_hint=source)
    return mod.launch(md, source, auto_quit_ms=gui_timeout)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--book", type=str, default=None, help="指定书籍")
    parser.add_argument("--all", action="store_true", help="扫描所有书籍并汇总")
    parser.add_argument("--gui", action="store_true",
                        help="扫描完成后以 NovaCard+NovaMarkdown 窗口显示 Markdown 报表")
    parser.add_argument("--gui-timeout", type=int, default=0,
                        help="报表窗口定时关闭（毫秒，0=常驻；供 CI/无人值守自检）")
    args = parser.parse_args()

    if args.gui:
        # 捕获扫描期所有 print（零侵入现有逻辑），原样回显后再弹 GUI。
        import contextlib
        import io

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            run_scan(args.book, args.all)
        raw = buf.getvalue()
        sys.stdout.write(raw)
        sys.exit(_launch_report_gui(raw, args.book, args.all, args.gui_timeout))
    else:
        run_scan(args.book, args.all)
