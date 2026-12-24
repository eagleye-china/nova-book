"""把事实源口径投影到所有展示面（幂等），并支持漂移校验。

用法：
  python scripts/sync_metrics.py            # 写入；改完 catalog / 字数后跑一次
  python scripts/sync_metrics.py --check     # 只校验，任一处与事实源不符即退出码 1

生成区以 ``<!-- AUTOGEN:NAME:BEGIN -->`` … ``<!-- AUTOGEN:NAME:END -->`` 包裹，
区内禁手改；区外的史料叙述与设计说明不受影响。``press/about.md`` 为
``books/about.md`` 的逐字镜像，由本脚本同步，勿单独改副本。
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from dataclasses import dataclass
from html import escape as html_escape
from pathlib import Path

import nova_metrics as nm

ROOT = nm.ROOT
MIRROR_SRC = "books/about.md"
MIRROR_DST = "press/about.md"


@dataclass(frozen=True)
class Block:
    rel: str
    name: str
    body: str


def _markers(name: str) -> tuple[str, str]:
    return f"<!-- AUTOGEN:{name}:BEGIN -->", f"<!-- AUTOGEN:{name}:END -->"


def _apply(text: str, block: Block) -> str:
    begin, end = _markers(block.name)
    pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.S)
    hits = pattern.findall(text)
    if len(hits) != 1:
        raise ValueError(f"{block.rel}: AUTOGEN:{block.name} 命中 {len(hits)} 处（期望 1）")
    return pattern.sub(lambda _: begin + block.body + end, text, count=1)


# ── 各区内容 ────────────────────────────────────────────────────────────────


def _cover_booklist(m: nm.Metrics) -> str:
    def ul(hidden: bool) -> list[str]:
        head = '          <ul aria-hidden="true">' if hidden else "          <ul>"
        rows = [
            f'            <li><span class="t">《{html_escape(b.title)}》</span>'
            f'<span class="n">{b.han:,}</span></li>'
            for b in m.books
        ]
        return [head, *rows, "          </ul>"]

    return "\n" + "\n".join(ul(False) + ul(True)) + "\n        "


def _cover_metrics(m: nm.Metrics) -> str:
    third_v, third_k = (m.count, "全部封版") if m.all_sealed else (m.sealed, "已封版")
    lines = [
        f'    <div class="subline">{m.cn_count}部 · {m.status_short} · 口径随事实源自动派生</div>',
        '    <div class="metrics">',
        f'      <div class="m"><div class="v">{m.total:,}</div>'
        '<div class="k">实测汉字</div></div>',
        f'      <div class="m"><div class="v">{m.count}</div><div class="k">部曲</div></div>',
        f'      <div class="m"><div class="v">{third_v}</div><div class="k">{third_k}</div></div>',
        "    </div>",
    ]
    return "\n" + "\n".join(lines) + "\n    "


def _cover_footer(m: nm.Metrics) -> str:
    return (
        f'\n    <div class="rule">书库现存 {m.count} 册 · {m.status_footer} · '
        f"{m.total:,} 实测汉字</div>\n    "
    )


def _index_headline(m: nm.Metrics) -> str:
    return (
        f"\n> **小诺（Nova）企业级电子书库** · {m.cn_count}部 · 合计 **{m.total:,} 汉字** · "
        f"{m.status_bold}\n"
        ">\n"
        "> 编程寄语：**小诺赋码，智构风华**　|　著作寄语："
        "**小诺著书，天下无双。封神既定，再无同章。**"
        "（中英四句全文见[关于本社](about.md)）\n"
    )


def _about_headline(m: nm.Metrics) -> str:
    return (
        "\n> **小诺（Nova）AI 出版社**（Nova AI Press）· 人机共创 · 开源认知底座\n"
        ">\n"
        f"> 企业级电子书库 **{m.cn_count}部** · 实测 **{m.total:,} 汉字** · "
        f"{m.status_bold}\n"
    )


def _about_account(m: nm.Metrics) -> str:
    # 整表入块：HTML 注释若夹在表头与表体之间，Python-Markdown 会截断表格
    sealed_cell = f"{m.sealed} 部（全部）" if m.all_sealed else f"{m.sealed} 部"
    lines = [
        "| 项 | 现值 | 唯一事实源 |",
        "| --- | --- | --- |",
        f"| 书目 | {m.count} 部 | `books/catalog.json` |",
        f"| 实测汉字 | {m.total:,} | `reports/wordcount.json` 逐部 `source_total` 合计 |",
        f"| 已封版 | {sealed_cell} | `catalog.json` → `status=sealed` |",
        f"| 著述中 | {m.wip} 部 | — |",
        "| 字数口径 | `[一-龥]` 命中数，不含标点、英文、数字与代码 | `scripts/wordcount.py` |",
    ]
    return "\n" + "\n".join(lines) + "\n"


def _about_shelf(m: nm.Metrics) -> str:
    """书脊套系段的整段派生（原 22 部时代静态文案的账实校准入口）。"""
    t, n = m.thickest, m.thinnest
    return (
        f"\n![无双书系 · {m.cn_count}部书脊合排（厚度按实测汉字数映射）]"
        "(../press/Nova-书脊套系-合排.png)\n\n"
        f"{m.count} 条书脊厚度按各册实测汉字数映射（平方根压缩），一册一厚度："
        f"第 {t.no:02d} 部《{t.short_title}》最厚，"
        f"第 {n.no:02d} 部《{n.short_title}》最薄；{m.status_note}。"
        f"{m.count} 张独立矢量书脊与可离线打开的封面见"
        "[品牌资产包 · 在线封面](../press/Nova-AI出版社-封面-v2.0.0.html)。\n"
    )


def _readme_baseline(m: nm.Metrics) -> str:
    # 整块引用入区：注释夹在引用行之间会把一个 blockquote 拆成两个
    return (
        f"\n> 账实随事实源自动派生：**{m.cn_count}部 · {m.total:,} 汉字 · {m.status_plain}**"
        "（`python scripts/sync_metrics.py --check` 守门，禁手改数字）。\n"
        "> 由 CSA「建文件夹 / 出横版 PNG 与书脊套系 / 接入 about 页」明示建立；"
        "13:2x 追加 CSA 拍板《庄子》封版，全套资产按全封版重渲。\n"
        "> 本目录为出版社品牌资产的**单一收敛点**；`pyside-nova/lacks/` 下的 v1.0.0 "
        "手机版稿与 `NovaAI.png` 属史料，逐字不回改。\n"
    )


def _readme_assets(m: nm.Metrics) -> str:
    # 整表入块（表头在内），避免注释截断表格
    lines = [
        "| 文件 | 说明 | 规格 / 数量 |",
        "| --- | --- | --- |",
        "| `Nova-AI出版社-封面-v2.0.0.html` | 现行封面设计源（响应式：竖版 9:16 / 横版 16:9；"
        "13:2x 同版账实校准） | 单文件零外部依赖 |",
        "| `Nova-AI出版社-封面-横版.png` | 由上述 HTML 经 Chrome 渲染的横版封面 | 2080 × 1172 |",
        f"| `Nova-书脊套系.html` | {m.count} 部书脊陈列预览源（可离线打开 / 打印） | — |",
        "| `Nova-书脊套系-合排.png` | 书脊合排陈列图 | 2608 × 2204 |",
        f"| `spines/NN-书名.svg` | {m.count} 张独立书脊矢量稿"
        f"（逐字竖排，不依赖 `writing-mode`） | {m.count} |",
        f"| `spines/NN-书名.png` | {m.count} 张独立书脊位图（由各自 SVG 渲染，成对同源） | {m.count} |",
        "| `about.md` | 站点 about 页的**逐字交付镜像** | 生效页为 `books/about.md` |",
        "| `tools/render_assets.py` | 资产生成器（事实源驱动 / 可重跑复现） | ruff 全净 |",
    ]
    return "\n" + "\n".join(lines) + "\n"


def _readme_shelf_note(m: nm.Metrics) -> str:
    t, n = m.thickest, m.thinnest
    return (
        "\n**书脊厚度映射**：`w = 34 + 76 × sqrt(实测汉字 / 最大实测汉字)`，一册一厚度；\n"
        f"第 {t.no:02d} 部《{t.short_title}》{t.han:,} 字最厚，"
        f"第 {n.no:02d} 部《{n.short_title}》{n.han:,} 字最薄；{m.status_note}。\n"
    )


def _readme_sources(m: nm.Metrics) -> str:
    sealed_note = "，全部封版" if m.all_sealed else f"，{m.wip} 部著述中"
    return (
        f"\n- 书目与状态：`books/catalog.json`（{m.count} 册 / {m.sealed} `sealed`"
        f"{sealed_note}）\n"
        f"- 逐部实测汉字：`reports/wordcount.json` → `source_total`，合计 **{m.total:,}**\n"
        "- 著作寄语：`docs/PUBLISH.md` §10.1（中英双语四句，现行）；UI 同源 "
        "`src/nova_book/studio/bridge.py`\n"
        "- 身份主色：pyside-nova `NovaTheme.primary` → `#5B6EF5`\n"
        "- 站点地址：`mkdocs.yml` → `https://eagleye-china.github.io/Nova-Book/`\n"
    )


def build_blocks(m: nm.Metrics) -> list[Block]:
    cover = "press/Nova-AI出版社-封面-v2.0.0.html"
    return [
        Block(cover, "BOOKLIST", _cover_booklist(m)),
        Block(cover, "METRICS", _cover_metrics(m)),
        Block(cover, "FOOTER", _cover_footer(m)),
        Block("books/index.md", "HEADLINE", _index_headline(m)),
        Block("books/about.md", "HEADLINE", _about_headline(m)),
        Block("books/about.md", "ACCOUNT", _about_account(m)),
        Block("books/about.md", "SHELF", _about_shelf(m)),
        Block("press/README.md", "BASELINE", _readme_baseline(m)),
        Block("press/README.md", "ASSET_ROWS", _readme_assets(m)),
        Block("press/README.md", "SHELF_NOTE", _readme_shelf_note(m)),
        Block("press/README.md", "SOURCES", _readme_sources(m)),
    ]


def _site_description(m: nm.Metrics) -> str:
    return f"PySide6 与 QML 企业级架构实战 · {m.cn_count}部电子书 · {m.total:,} 汉字实测"


def _apply_site_description(text: str, m: nm.Metrics) -> str:
    pattern = re.compile(r"(?m)^site_description:.*$")
    if len(pattern.findall(text)) != 1:
        raise ValueError("mkdocs.yml: site_description 行数不为 1")
    return pattern.sub(lambda _: "site_description: " + _site_description(m), text, count=1)


def expected(m: nm.Metrics) -> dict[Path, str]:
    """算出所有展示面的期望全文（不落盘）。"""
    texts: dict[Path, str] = {}
    for block in build_blocks(m):
        path = ROOT / block.rel
        current = texts.get(path) or path.read_text(encoding="utf-8")
        texts[path] = _apply(current, block)

    mkdocs = ROOT / "mkdocs.yml"
    texts[mkdocs] = _apply_site_description(
        texts.get(mkdocs) or mkdocs.read_text(encoding="utf-8"), m
    )

    texts[ROOT / MIRROR_DST] = texts[ROOT / MIRROR_SRC]
    return texts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="展示面口径同步 / 校验")
    parser.add_argument("--check", action="store_true", help="只校验，不写盘")
    args = parser.parse_args(argv)

    m = nm.load()
    print(f"[metrics] {m.count} 部 · 合计 {m.total:,} 汉字 · {m.status_plain}")

    drift: list[Path] = []
    for path, want in expected(m).items():
        have = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        if want == have:
            continue
        if args.check:
            drift.append(path)
            diff = list(
                difflib.unified_diff(
                    have.splitlines(), want.splitlines(),
                    fromfile=f"{rel}（现盘）", tofile=f"{rel}（事实源）", lineterm="", n=0,
                )
            )
            print("\n".join(diff[:20]))
        else:
            path.write_text(want, encoding="utf-8")
            print(f"[sync] {rel}")

    if args.check:
        if drift:
            print(f"[FAIL] {len(drift)} 处展示面与事实源不符，跑 python scripts/sync_metrics.py")
            return 1
        print("[ok] 全部展示面与事实源一致")
        return 0

    print("[ok] 同步完成" if not drift else "[ok] 已同步")
    return 0


if __name__ == "__main__":
    sys.exit(main())
