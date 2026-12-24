#!/usr/bin/env python3
"""出版社单一门禁入口（《AI_PUBLISHER_ROADMAP.md》#5 落地）。

用法：
    python scripts/check_all.py            # 快门禁全量（约 15 秒，收尾必跑）
    python scripts/check_all.py --strict   # 追加 mkdocs build --strict（本地约 23 分钟，一般交 CI）

退出码语义：0 全绿 / 1 有阻断项 / 2 仅有告警（不阻断）。
门禁分层：本地快门禁负责账实相符；全量 strict 在 CI 跑一次即可，不本地反复重跑。
ruff 范围为活跃公共脚本；历史生成器（series08 等）的既有基线告警不纳入，避免触碰封版书稿生成物。
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"

ACTIVE_SCRIPTS = [
    "_press_core.py",
    "book_paths.py",
    "check_all.py",
    "check_site_links.py",
    "check_standards.py",
    "gen_catalog.py",
    "gen_cover_thumbs.py",
    "md_checker.py",
    "nova_metrics.py",
    "sync_metrics.py",
    "wordcount.py",
]


def check_cmd(label: str, argv: list[str], *, tail: int = 6, warn_only: bool = False) -> int:
    t0 = time.perf_counter()
    proc = subprocess.run(
        argv, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    dt = time.perf_counter() - t0
    lines = (proc.stdout + proc.stderr).strip().splitlines()
    shown = lines[-tail:] if tail > 0 and len(lines) > tail else lines

    if proc.returncode == 0:
        status = "PASS"
    elif proc.returncode == 2 and warn_only:
        status = "WARN"
    else:
        status = "FAIL"
    print(f"[{status}] {label} ({dt:.1f}s)")
    for line in shown:
        if line.strip():
            print(f"       {line}")

    if status == "FAIL":
        return 1
    if status == "WARN":
        return 2
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="追加本机 mkdocs build --strict（慢）")
    args = parser.parse_args()

    py = sys.executable
    ruff = [
        py, "-m", "ruff", "check",
        *(str(SCRIPTS / name) for name in ACTIVE_SCRIPTS),
        str(ROOT / "tests" / "test_press_core.py"),
    ]

    steps: list[tuple[str, list[str], int, bool]] = [
        ("七部读法幂等 (gen_series09 --check)", [py, "scripts/gen_series09.py", "--check"], 2, False),
        ("封皮缩略图 (102/102)", [py, "scripts/gen_cover_thumbs.py", "--check"], 4, False),
        ("字数账实 (wordcount --check)", [py, "scripts/wordcount.py", "--check"], 2, False),
        ("字数达标 (wordcount --target all)", [py, "scripts/wordcount.py", "--target", "all"], 3, False),
        ("四处展示面同步 (gen_catalog --check)", [py, "scripts/gen_catalog.py", "--check"], 3, False),
        ("八面指标派生 (sync_metrics --check)", [py, "scripts/sync_metrics.py", "--check"], 3, False),
        ("站点断链 (check_site_links)", [py, "scripts/check_site_links.py"], 3, False),
        ("书稿空壳 (md_checker --all)", [py, "scripts/md_checker.py", "--all"], 3, False),
        ("公共内核单测 (unittest)", [py, "-m", "unittest", "discover", "-s", "tests"], 4, False),
        ("代码风格 (ruff · 活跃公共脚本)", ruff, 6, False),
        ("标准引用一致性 (check_standards)", [py, "scripts/check_standards.py"], 6, True),
    ]
    if args.strict:
        steps.append(("站点全量严格构建 (mkdocs build --strict)", ["mkdocs", "build", "--strict"], 8, False))

    print("=" * 72)
    suffix = "（含 strict）" if args.strict else "（快门禁）"
    print(f"nova-book 单一门禁入口 · {len(steps)} 项{suffix}")
    print("=" * 72)

    t0 = time.perf_counter()
    blocked = 0
    warned = 0
    for label, argv, tail, warn_only in steps:
        rc = check_cmd(label, argv, tail=tail, warn_only=warn_only)
        if rc == 1:
            blocked += 1
        elif rc == 2:
            warned += 1

    dt = time.perf_counter() - t0
    print("=" * 72)
    if blocked:
        print(f"结论：FAIL · {blocked} 项阻断 / {warned} 项告警 · 用时 {dt:.1f}s")
        return 1
    if warned:
        print(f"结论：WARN · 0 项阻断 / {warned} 项告警 · 用时 {dt:.1f}s")
        return 2
    print(f"结论：ALL GREEN · {len(steps)}/{len(steps)} 项通过 · 用时 {dt:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
