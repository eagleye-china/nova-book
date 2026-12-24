#!/usr/bin/env python3
"""出版社工具链单元测试（unittest，零外部依赖）。

    python -m unittest discover -s tests -v

覆盖：公共内核口径、站点封面路径、区域派生、治理基线文件、门禁入口完整性。
不触碰书稿、不写任何文件。
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import _press_core as pc  # noqa: E402
import check_all  # noqa: E402
import md_checker  # noqa: E402


class PressCoreTest(unittest.TestCase):
    def test_count_han_only_cjk(self):
        self.assertEqual(pc.count_han("汉字 ABC 123，。"), 2)
        self.assertEqual(pc.count_han(""), 0)

    def test_in_scope_dirs(self):
        for name in ("00_卷首", "01_卷一", "附录", "附录B", "inbox", "INBOX"):
            self.assertTrue(pc.is_in_scope_dir(name), name)
        for name in ("", "tools", "code", "images"):
            self.assertFalse(pc.is_in_scope_dir(name), name)

    def test_cover_paths_match_catalog(self):
        catalog = pc.load_json(pc.CATALOG_FILE)
        for book in catalog["books"]:
            bid = book["id"]
            stem = pc.cover_stem(bid)
            self.assertEqual(stem, f"cover{bid[4:12]}_{bid[13:]}")
            src = ROOT / "images" / bid[4:8] / bid[8:10] / bid[10:12] / f"{stem}.png"
            self.assertTrue(src.is_file(), f"missing source cover: {src}")
            thumb = ROOT / pc.site_cover_rel(bid)
            self.assertTrue(thumb.is_file(), f"missing thumb: {thumb}")
            self.assertEqual(pc.site_cover_rel(bid), f"images/thumbs/{stem}.webp")

    def test_region_replace_roundtrip(self):
        text = "A\n<!-- CATALOG:BEGIN -->\nold\n<!-- CATALOG:END -->\nB\n"
        self.assertEqual(
            pc.replace_region(text, "CATALOG", "new"),
            "A\n<!-- CATALOG:BEGIN -->\nnew\n<!-- CATALOG:END -->\nB\n",
        )
        with self.assertRaises(ValueError):
            pc.replace_region(text, "MISSING", "x")

    def test_governance_baselines_valid(self):
        glossary = pc.load_json(ROOT / "docs" / "glossary_baseline.json")
        self.assertEqual(glossary["schema"], "nova-book/glossary-baseline/v1")
        self.assertGreaterEqual(len(glossary["terms"]), 10)
        for item in glossary["terms"]:
            for key in ("term", "definition", "unit", "source", "books"):
                self.assertIn(key, item)
            self.assertTrue(item["source"].strip())

        registry = pc.load_json(ROOT / "docs" / "standards_registry.json")
        self.assertEqual(registry["schema"], "nova-book/standards-registry/v1")
        self.assertGreaterEqual(len(registry["standards"]), 10)
        for rel in registry["scope"]:
            self.assertTrue((ROOT / rel).is_file(), rel)

    def test_check_all_active_scripts_exist(self):
        for name in check_all.ACTIVE_SCRIPTS:
            self.assertTrue((SCRIPTS / name).is_file(), name)

    def test_legacy_copyright_placeholders_registered(self):
        catalog = pc.load_json(pc.CATALOG_FILE)
        ids = {b["id"] for b in catalog["books"]}
        placeholder = ROOT / "00_卷首" / "02_版权页.md"
        for bid in md_checker.LEGACY_COPYRIGHT_PLACEHOLDERS:
            self.assertIn(bid, ids)
            self.assertTrue(md_checker._is_legacy_duplicate_copyright(bid, placeholder, 0))
        self.assertFalse(md_checker._is_legacy_duplicate_copyright(
            "book20261130_01", placeholder, 0
        ))
        self.assertFalse(md_checker._is_legacy_duplicate_copyright(
            "book20261127_01", ROOT / "00_卷首" / "01_扉页.md", 0
        ))

    def test_errata_append_only_head_preserved(self):
        text = (ROOT / "ERRATA.md").read_text(encoding="utf-8")
        self.assertIn("**append-only**", text)
        self.assertIn("| 勘误编号 `ERR-YYYYMMDD-NN` |", text)
        self.assertIn("截至 2026-12-04，全库 79 部封版书目均无勘误登记", text)
        self.assertIn("账实更新（2026-12-24，追加说明，非勘误行）", text)


if __name__ == "__main__":
    unittest.main()
