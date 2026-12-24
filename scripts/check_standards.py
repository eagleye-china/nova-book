#!/usr/bin/env python3
"""标准编号引用一致性机检（告警级，不阻断，退出码 0 全绿 / 2 仅告警）。

按 docs/standards_registry.json 核对书稿附录 B/E 中出现的标准编号：
  · 书稿出现但登记簿未收录 → 告警（新增引用需登记）
  · 登记簿收录但书稿未出现 → 告警（可能已下线，需复核）

边界：本脚本只做「引用 ↔ 登记簿」一致性核对，不联网、不宣称标准现行/废止状态；
版本有效性以正式发布版本为准，由 CSA 季度复核（docs/RELEASE_CHECKLIST.md）。
"""

from __future__ import annotations

import re
import sys

import _press_core as pc

ROOT = pc.PROJECT_ROOT
REGISTRY = ROOT / "docs" / "standards_registry.json"

CODE_RE = re.compile(
    r"(?:GB/T|GB|IEC|ISO/IEC|ISO|Q/[A-Z]+)\s*\d+(?:\.\d+)?(?:-\d{4})?"
)


def normalize(code: str) -> str:
    return re.sub(r"\s+", " ", code).strip()


def main() -> int:
    registry = pc.load_json(REGISTRY)
    expected = {normalize(item["code"]) for item in registry["standards"]}
    found: set[str] = set()
    missing_files: list[str] = []

    for rel in registry["scope"]:
        path = ROOT / rel
        if not path.is_file():
            missing_files.append(rel)
            continue
        found.update(normalize(m.group(0)) for m in CODE_RE.finditer(path.read_text(encoding="utf-8")))

    unregistered = sorted(found - expected)
    absent = sorted(expected - found)

    print(
        f"[标准引用核对] 登记 {len(expected)} 项 · 书稿实测 {len(found)} 项"
        f" · 范围 {len(registry['scope'])} 文件"
    )
    for rel in missing_files:
        print(f"  [WARN] 范围文件不存在：{rel}")
    for code in unregistered:
        print(f"  [WARN] 书稿出现但未登记：{code}")
    for code in absent:
        print(f"  [WARN] 登记但未在书稿出现：{code}")

    if missing_files or unregistered or absent:
        print("结论：WARN（仅告警，不阻断；以正式发布版本为准，CSA 季度复核）")
        return 2
    print("结论：PASS（引用与登记簿逐项一致）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
