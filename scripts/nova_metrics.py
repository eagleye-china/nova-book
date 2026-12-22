"""Nova 书库 · 展示面口径派生层（部数 / 汉字总数 / 封版状态的唯一来源）。

事实源：
  · ``books/catalog.json``      部次 · 书名 · status
  · ``reports/wordcount.json``  逐部实测 ``source_total``

站点首页、about、封面、书脊、``mkdocs.yml`` 与 ``press/README.md`` 里的口径数字
一律经本模块派生，禁止各展示面手写常量——否则书目一变就要人工校准 N 处，
且必然漏掉某一处（12-02 13:2x 就手工校准了 10 处）。
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_STATUS = ("sealed", "writing")
_DIGITS = "零一二三四五六七八九"


def cn_num(n: int) -> str:
    """0~999 的汉字数字；越界即报，避免静默产出错误文案。

    12-22 七部立项后书目达 102 部，原 0..99 上限在 sync_metrics 处溢出，
    按「刻度要改，先改法源」把上限扩到百位；百位后段沿用口语规范：
    102→一百零二、110→一百一十、120→一百二十、999→九百九十九。
    """
    if not 0 <= n <= 999:
        raise ValueError(f"中文数字仅支持 0..999，收到 {n}")
    if n < 10:
        return _DIGITS[n]
    if n < 100:
        tens, ones = divmod(n, 10)
        head = "十" if tens == 1 else _DIGITS[tens] + "十"
        return head + (_DIGITS[ones] if ones else "")
    hundreds, rest = divmod(n, 100)
    head = _DIGITS[hundreds] + "百"
    if rest == 0:
        return head
    if rest < 10:
        return head + "零" + _DIGITS[rest]
    if rest < 20:
        return head + "一十" + (_DIGITS[rest - 10] if rest > 10 else "")
    tens, ones = divmod(rest, 10)
    return head + _DIGITS[tens] + "十" + (_DIGITS[ones] if ones else "")


@dataclass(frozen=True)
class Book:
    no: int
    book_id: str
    title: str
    han: int
    status: str

    @property
    def sealed(self) -> bool:
        return self.status == "sealed"

    @property
    def state_zh(self) -> str:
        return "已封版" if self.sealed else "著述中"

    @property
    def short_title(self) -> str:
        """书脊 / 备注用的简称（去掉副标题分隔符之后的部分）。"""
        return re.split(r"[：—]", self.title)[0]


@dataclass(frozen=True)
class Metrics:
    books: tuple[Book, ...]

    @property
    def count(self) -> int:
        return len(self.books)

    @property
    def total(self) -> int:
        return sum(b.han for b in self.books)

    @property
    def sealed(self) -> int:
        return sum(1 for b in self.books if b.sealed)

    @property
    def wip(self) -> int:
        return self.count - self.sealed

    @property
    def all_sealed(self) -> bool:
        return self.wip == 0

    @property
    def cn_count(self) -> str:
        return cn_num(self.count)

    @property
    def status_plain(self) -> str:
        if self.all_sealed:
            return f"{self.count} 部全部封版"
        return f"{self.sealed} 部已封版 · {self.wip} 部著述中"

    @property
    def status_bold(self) -> str:
        return f"**{self.status_plain}**"

    @property
    def status_note(self) -> str:
        if self.all_sealed:
            return f"{self.sealed} 部全部封版"
        return f"{self.sealed} 部已封版 / {self.wip} 部著述中"

    @property
    def status_short(self) -> str:
        """与「N 部」并列时用，避免「二十二部 · 22 部全部封版」的表意重复。"""
        return "全部封版" if self.all_sealed else self.status_note

    @property
    def status_footer(self) -> str:
        return "全部已封版" if self.all_sealed else self.status_note

    @property
    def thickest(self) -> Book:
        return max(self.books, key=lambda b: b.han)

    @property
    def thinnest(self) -> Book:
        return min(self.books, key=lambda b: b.han)


def load(root: Path | None = None) -> Metrics:
    """读事实源并做三向校验：书目齐全、状态合法、无多余字数条目。"""
    base = root or ROOT
    catalog = json.loads((base / "books/catalog.json").read_text(encoding="utf-8"))
    wc = json.loads((base / "reports/wordcount.json").read_text(encoding="utf-8"))

    books: list[Book] = []
    for no, item in enumerate(catalog["books"], 1):
        book_id = item["id"]
        if book_id not in wc:
            raise KeyError(f"reports/wordcount.json 缺 {book_id}，请先跑 scripts/wordcount.py")
        status = item["status"]
        if status not in VALID_STATUS:
            raise ValueError(f"{book_id} 的 status={status!r} 不在 {VALID_STATUS}")
        books.append(
            Book(no, book_id, item["title_zh"], wc[book_id]["source_total"], status)
        )

    stray = set(wc) - {b.book_id for b in books}
    if stray:
        raise ValueError(f"reports/wordcount.json 含 catalog 外书目：{sorted(stray)}")

    return Metrics(tuple(books))
