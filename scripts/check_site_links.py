"""站点链接门禁：按仓库真实文件系统校验 books/ 下所有 md 内链、图片与 HTML src/href 引用。

站点根相对路径（images/、press/，由 docs/hooks.py 注入）按仓库根解析，
与浏览器在 /nova-book/ 站点根下对该路径的解析一致。

背景：MkDocs 校验器把 ``docs_dir: books`` 下的 ``../../../../../../images/...``
判为越界（书稿引用指向仓库根 images/YYYY/MM/DD/，浏览器侧由 docs/hooks.py 注入后解析正确），
属已知误报。本脚本按仓库文件系统口径独立验证每个相对引用的目标真实存在，
既不依赖 MkDocs 的边界判定，也不因 validation 豁免而放松验收。

用法：
    python scripts/check_site_links.py            # 全量校验，失败 EXIT=1
    python scripts/check_site_links.py --report   # 逐条列出通过项

新文件须 ruff 全净（Nova 工作区铁律）。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BOOKS_DIR = PROJECT_ROOT / "books"

# 匹配 Markdown 行内链接/图片的目标部分：![alt](target) 或 [text](target)
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
# 书目封皮等行内 HTML 的 src/href，同样纳入真实文件系统校验
HTML_ATTR_RE = re.compile(r'(?:src|href)="([^"]+)"')
HTML_TAG_RE = re.compile(r"<(?:img|a)\b", re.IGNORECASE)
# 行内代码里的示例标签（如 `...svg` 占位符）不是真引用
CODE_SPAN_RE = re.compile(r"`[^`]*`")
# 跳过外部协议与页内锚点
SKIP_PREFIXES = ("http://", "https://", "mailto:", "#", "data:")


def resolve_target(source: Path, raw: str) -> Path | None:
    """把 md 中的相对引用解析为仓库内真实路径；外部引用返回 None。"""
    target = raw.split("#", maxsplit=1)[0].strip()
    if not target or target.startswith(SKIP_PREFIXES):
        return None
    # 绝对站点路径（以 / 开头）映射回仓库根
    if target.startswith("/"):
        return PROJECT_ROOT / target.lstrip("/")
    # 站点根相对路径：docs/hooks.py 注入的 images/ 与 press/（books/index.md 在站点根）
    if target.startswith(("images/", "press/")):
        return PROJECT_ROOT / target
    return (source.parent / target).resolve()


def scan() -> tuple[int, list[str], list[str]]:
    """扫描全部书稿，返回 (引用总数, 断链列表, 通过明细)。"""
    total = 0
    broken: list[str] = []
    passed: list[str] = []

    for md in sorted(BOOKS_DIR.rglob("*.md")):
        for lineno, line in enumerate(md.read_text(encoding="utf-8").splitlines(), start=1):
            targets = LINK_RE.findall(line)
            prose = CODE_SPAN_RE.sub("", line)
            if HTML_TAG_RE.search(prose):
                targets.extend(HTML_ATTR_RE.findall(prose))
            for raw in targets:
                resolved = resolve_target(md, raw)
                if resolved is None:
                    continue
                total += 1
                rel_md = md.relative_to(PROJECT_ROOT).as_posix()
                detail = f"{rel_md}:{lineno}: {raw}"
                if resolved.exists():
                    passed.append(detail)
                else:
                    broken.append(f"{detail} -> {resolved.relative_to(PROJECT_ROOT).as_posix()}")

    return total, broken, passed


def main() -> int:
    """入口：打印门禁摘要并按断链数返回退出码。"""
    parser = argparse.ArgumentParser(description="校验站点 md 内链与图片引用")
    parser.add_argument("--report", action="store_true", help="逐条列出通过项")
    args = parser.parse_args()

    total, broken, passed = scan()
    if args.report:
        for item in passed:
            print(f"PASS {item}")
    for item in broken:
        print(f"FAIL {item}")

    print(f"\n[站点链接门禁] 引用 {total} · 断链 {len(broken)} · 通过 {total - len(broken)}")
    if broken:
        print("结论：FAIL（存在断链，阻断部署）")
        return 1
    print("结论：PASS（全部引用目标真实存在）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
