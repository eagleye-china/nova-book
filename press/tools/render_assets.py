"""Nova AI 出版社 · 品牌资产生成器（横版封面 PNG + 全量书脊套系）。

事实源：books/catalog.json + reports/wordcount.json（唯一，禁手改）
渲染：Playwright + 系统 Chrome（file:// 本地、零网络）
用法：python press/tools/render_assets.py

产出（全部落在 press/）：
  · Nova-AI出版社-封面-横版.png      16:9 横版封面（由 v2.0.0 HTML 渲染）
  · Nova-书脊套系.html / -合排.png    全量书脊陈列图（宽度 ∝ 实测汉字数，部数随事实源）
  · spines/NN-书名.svg / .png        逐部独立书脊（矢量 + 位图成对，数量随事实源）

新文件须 ruff 全净（Nova 工作区铁律）。
"""

from __future__ import annotations

import math
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import nova_metrics as nm  # noqa: E402
import sync_metrics  # noqa: E402

PRESS = ROOT / "press"
SPINES = PRESS / "spines"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

PRIMARY = "#5B6EF5"
CYAN = "#2EE6D6"
GOLD = "#FFD54F"
INK = "#EAF0FF"
MUTED = "#9AA6D6"
SPINE_H = 860
FONT = '"PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif'


def load_rows() -> tuple[list[dict], nm.Metrics]:
    """书目 / 字数 / 状态一律经 scripts/nova_metrics.py 派生，本脚本不读原始 JSON。"""
    metrics = nm.load()
    rows = [
        {
            "no": b.no,
            "id": b.book_id,
            "title": b.title,
            "han": b.han,
            "status": b.status,
        }
        for b in metrics.books
    ]
    return rows, metrics


def width_of(han: int, max_han: int) -> int:
    """书脊厚度 ∝ 实测汉字数（平方根压缩，避免单册过厚）。"""
    return round(34 + 76 * math.sqrt(han / max_han))


def safe_name(row: dict) -> str:
    short = re.split(r"[：—]", row["title"])[0][:14]
    short = re.sub(r'[\\/:*?"<>|]', "", short).strip()
    return f"{row['no']:02d}-{short}"


def spine_svg(row: dict, width: int) -> str:
    """单册书脊矢量稿：逐字竖排，任何 SVG 渲染器都不依赖 writing-mode。"""
    cx = width / 2
    wip = row["status"] == "writing"
    tone = GOLD if wip else CYAN
    state = "著述中" if wip else "已封版"
    gid = f"bg{row['no']:02d}"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{SPINE_H}" '
        f'viewBox="0 0 {width} {SPINE_H}" role="img" '
        f'aria-label="第 {row["no"]:02d} 部《{escape(row["title"])}》书脊">',
        "<defs>",
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">',
        '<stop offset="0%" stop-color="#26307A"/>',
        '<stop offset="55%" stop-color="#141A4A"/>',
        '<stop offset="100%" stop-color="#0B0E2A"/>',
        "</linearGradient>",
        "</defs>",
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{SPINE_H - 1}" '
        f'rx="3" fill="url(#{gid})" stroke="{PRIMARY}" stroke-opacity=".32"/>',
        f'<rect x="0" y="0" width="{width}" height="4" fill="{tone}"/>',
        # 星核
        (
            f'<path d="M{cx:.1f} 40 C{cx + 2:.1f} 50 {cx + 6:.1f} 54 {cx + 15:.1f} 58 '
            f'C{cx + 6:.1f} 62 {cx + 2:.1f} 66 {cx:.1f} 76 '
            f'C{cx - 2:.1f} 66 {cx - 6:.1f} 62 {cx - 15:.1f} 58 '
            f'C{cx - 6:.1f} 54 {cx - 2:.1f} 50 {cx:.1f} 40 Z" fill="{PRIMARY}"/>'
        ),
        f'<circle cx="{cx:.1f}" cy="58" r="2.6" fill="#FFFFFF"/>',
        # 卷次
        f'<text x="{cx:.1f}" y="104" text-anchor="middle" font-size="12" '
        f'font-family="{FONT}" fill="{GOLD}" letter-spacing="1">{row["no"]:02d}</text>',
    ]
    # 书名逐字竖排
    for i, ch in enumerate(row["title"]):
        y = 150 + i * 19
        if y > 690:
            break
        out.append(
            f'<text x="{cx:.1f}" y="{y}" text-anchor="middle" font-size="15" '
            f'font-family="{FONT}" fill="{INK}" letter-spacing="1">{escape(ch)}</text>'
        )
    out.extend(
        [
            f'<text x="{cx:.1f}" y="748" text-anchor="middle" font-size="8" '
            f'font-family="{FONT}" fill="{MUTED}">小诺 著</text>',
            f'<text x="{cx:.1f}" y="786" text-anchor="middle" font-size="8" '
            f'font-family="ui-monospace,Consolas,monospace" fill="{CYAN}">{row["han"]:,}</text>',
            f'<text x="{cx:.1f}" y="822" text-anchor="middle" font-size="9" '
            f'font-family="{FONT}" fill="{tone}">{state}</text>',
            "</svg>",
        ]
    )
    return "\n".join(out)


def shelf_html(rows: list[dict], max_han: int, m: nm.Metrics) -> str:
    items = []
    for row in rows:
        width = width_of(row["han"], max_han)
        wip = row["status"] == "writing"
        cls = "spine wip" if wip else "spine"
        state = "著述中" if wip else "已封版"
        tip = f'第 {row["no"]:02d} 部《{escape(row["title"])}》 · {row["han"]:,} 汉字 · {state}'
        items.append(
            f'<div class="{cls}" style="--w:{width}px" title="{tip}">'
            '<span class="star"><svg viewBox="0 0 24 24" aria-hidden="true">'
            '<path d="M12 1 C13.4 9.2 14.8 10.6 23 12 '
            'C14.8 13.4 13.4 14.8 12 23 '
            'C10.6 14.8 9.2 13.4 1 12 '
            f'C9.2 10.6 10.6 9.2 12 1 Z" fill="{PRIMARY}"/>'
            '<circle cx="12" cy="12" r="2" fill="#FFFFFF"/>'
            '</svg></span>'
            f'<span class="no">{row["no"]:02d}</span>'
            f'<span class="title">{escape(row["title"])}</span>'
            '<span class="author">小诺 著</span>'
            f'<span class="han">{row["han"]:,}</span>'
            f'<span class="st">{state}</span>'
            "</div>"
        )
    status_note = m.status_note
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>Nova · AI 出版社 · 书脊套系（{m.cn_count}部）</title>
<style>
  :root {{ --primary:{PRIMARY}; --cyan:{CYAN}; --gold:{GOLD};
           --ink:{INK}; --muted:{MUTED}; }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background:#05071A; font-family:{FONT}; padding:28px; }}
  .poster {{
    width:max-content; padding:38px 46px 26px;
    background:radial-gradient(130% 90% at 50% 0%,#1B2358 0%,#0B0E2A 70%);
    border:1px solid rgba(255,255,255,.12); border-radius:18px;
    box-shadow:0 24px 70px rgba(0,0,0,.6), inset 0 1px 0 rgba(255,255,255,.14);
  }}
  header {{ text-align:center; color:var(--ink); margin-bottom:26px; }}
  .kicker {{ font-size:11px; letter-spacing:6px; color:var(--muted); }}
  h1 {{ margin-top:8px; font-size:30px; letter-spacing:8px; font-weight:700;
        background:linear-gradient(180deg,#FFF,#B9C6FF 60%,var(--primary));
        -webkit-background-clip:text; background-clip:text; color:transparent; }}
  .sub {{ margin-top:8px; font-size:11px; letter-spacing:2px; color:var(--muted); }}
  .shelf {{
    display:flex; align-items:flex-end; gap:2px;
    padding:18px 16px 0; border-bottom:12px solid #1A2151;
    border-radius:6px 6px 0 0;
    background:linear-gradient(180deg,transparent,rgba(91,110,245,.10));
  }}
  .spine {{
    position:relative; width:var(--w); height:{SPINE_H}px; flex:0 0 auto;
    border-radius:4px 4px 0 0; overflow:hidden;
    background:linear-gradient(180deg,#26307A 0%,#141A4A 55%,#0B0E2A 100%);
    border:1px solid rgba(91,110,245,.32);
    box-shadow:inset -3px 0 6px rgba(0,0,0,.42), inset 2px 0 3px rgba(255,255,255,.08);
    display:flex; flex-direction:column; align-items:center;
    padding:14px 0 12px; color:var(--ink);
  }}
  .spine::before {{ content:""; position:absolute; top:0; left:0; right:0;
                    height:3px; background:var(--cyan); }}
  .spine.wip::before {{ background:var(--gold); }}
  .spine .star {{ width:16px; height:16px; margin:4px 0 10px; flex:0 0 auto; }}
  .spine .star svg {{ width:100%; height:100%; display:block; }}
  .spine .no {{ font-size:11px; color:var(--gold); letter-spacing:1px; flex:0 0 auto; }}
  .spine .title {{
    writing-mode:vertical-rl; text-orientation:mixed;
    margin-top:18px; flex:1 1 auto; min-height:0;
    font-size:15px; letter-spacing:3px; line-height:1;
    overflow:hidden; white-space:nowrap;
  }}
  .spine .author {{ font-size:8px; color:var(--muted); flex:0 0 auto; margin-bottom:8px; }}
  .spine .han {{ font-family:ui-monospace,Consolas,monospace;
                 font-size:8px; color:var(--cyan); flex:0 0 auto; }}
  .spine .st {{ font-size:9px; color:var(--cyan); flex:0 0 auto; margin-top:6px; }}
  .spine.wip .st {{ color:var(--gold); }}
  footer {{ display:flex; justify-content:space-between; gap:24px;
            margin-top:20px; color:var(--muted); font-size:10.5px; letter-spacing:1px; }}
  footer b {{ color:var(--gold); font-weight:600; }}
</style>
</head>
<body>
<div class="poster">
  <header>
    <div class="kicker">NOVA AI PRESS · SPINE COLLECTION</div>
    <h1>无双书系 · {m.cn_count}部</h1>
    <div class="sub">书脊厚度按实测汉字数映射 · 一册一厚度 · {status_note}</div>
  </header>
  <div class="shelf">
    {''.join(items)}
  </div>
  <footer>
    <div><b>{m.total:,}</b> 实测汉字 · 小诺（Nova）著 · 著作寄语：小诺著书，天下无双。／封神既定，再无同章。</div>
    <div>identity {PRIMARY} · 口径随事实源自动派生</div>
  </footer>
</div>
</body>
</html>
"""


def render() -> None:
    # 先同步展示面（封面 HTML / about / README / site_description），再出图，避免图与文案脱节
    if sync_metrics.main([]) != 0:
        raise SystemExit("[err] 展示面口径同步失败")
    rows, m = load_rows()
    max_han = max(r["han"] for r in rows)
    SPINES.mkdir(parents=True, exist_ok=True)
    # 书名进入文件名：只让事实源之外的孤儿书脊退场；同名文件走覆盖写，零批量删除。
    wanted = {f"{safe_name(row)}.svg" for row in rows} | {
        f"{safe_name(row)}.png" for row in rows
    }
    for stale in SPINES.glob("*"):
        if stale.suffix in {".svg", ".png"} and stale.name not in wanted:
            stale.unlink()

    for row in rows:
        width = width_of(row["han"], max_han)
        (SPINES / f"{safe_name(row)}.svg").write_text(
            spine_svg(row, width), encoding="utf-8"
        )

    shelf_path = PRESS / "Nova-书脊套系.html"
    shelf_path.write_text(shelf_html(rows, max_han, m), encoding="utf-8")

    cover_html = PRESS / "Nova-AI出版社-封面-v2.0.0.html"
    wide_png = PRESS / "Nova-AI出版社-封面-横版.png"
    shelf_png = PRESS / "Nova-书脊套系-合排.png"

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME,
            headless=True,
            args=["--no-sandbox", "--disable-gpu", "--font-render-hinting=none"],
        )
        # 1) 横版封面（走 @media min-width:880px 布局）
        page = browser.new_page(
            viewport={"width": 1280, "height": 900}, device_scale_factor=2
        )
        page.goto(cover_html.as_uri(), wait_until="load")
        page.wait_for_timeout(500)
        page.locator(".cover").screenshot(path=str(wide_png))

        # 2) 书脊合排陈列图
        shelf = browser.new_page(
            viewport={"width": 1600, "height": 1500}, device_scale_factor=2
        )
        shelf.goto(shelf_path.as_uri(), wait_until="load")
        shelf.wait_for_timeout(400)
        shelf.locator(".poster").screenshot(path=str(shelf_png))

        # 3) 逐张独立书脊 PNG（直接渲染矢量 SVG，成对同源；数量随事实源）
        gallery = "<!DOCTYPE html><html><head><meta charset='utf-8'></head><body "
        gallery += "style='margin:0;background:#05071A;display:flex;flex-wrap:wrap;gap:6px;padding:10px'>"
        for row in rows:
            gallery += (SPINES / f"{safe_name(row)}.svg").read_text(encoding="utf-8")
        gallery += "</body></html>"
        third = browser.new_page(
            viewport={"width": 1500, "height": 1000}, device_scale_factor=2
        )
        third.set_content(gallery, wait_until="load")
        svgs = third.locator("svg")
        for i, row in enumerate(rows):
            svgs.nth(i).screenshot(path=str(SPINES / f"{safe_name(row)}.png"))
        browser.close()

    print(f"[ok] 书目 {m.count} 部 / 合计 {m.total:,} 汉字 · {m.status_plain}")
    print(f"[ok] 横版封面 -> {wide_png.name}")
    print(f"[ok] 书脊合排 -> {shelf_png.name}")
    print(f"[ok] 独立书脊 -> spines/ {len(rows)} SVG + {len(rows)} PNG")
    print("[ok] 事实源：books/catalog.json + reports/wordcount.json（经 scripts/nova_metrics.py）")


if __name__ == "__main__":
    render()
