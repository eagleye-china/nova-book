# 封版与发布清单（RELEASE CHECKLIST）

> 落地《AI_PUBLISHER_ROADMAP.md》#10；与 `PUBLISHER.md` 第六条「发布边界」交叉引用。
> 口径：出版社工具链只做本地事实核对、书稿生成与机检；**commit / push / tag / PyPI / 站点发布一律归 CSA 决策**。

## 一、机检门禁（本地全绿即停手）

统一入口：`python scripts/check_all.py`（约 12 秒，11 项 ALL GREEN）。

| # | 门禁 | 命令 | 判据 |
| --- | --- | --- | --- |
| 1 | 书稿幂等 | `python scripts/gen_series09.py --check` | 404 章 / 404 图版逐字节一致 |
| 2 | 封皮缩略图 | `python scripts/gen_cover_thumbs.py --check` | 102/102 WebP 与尺寸一致 |
| 3 | 字数账实 | `python scripts/wordcount.py --check` | `reports/wordcount.json` 零虚报 |
| 4 | 字数达标 | `python scripts/wordcount.py --target all` | 102 部全部 `PASS` |
| 5 | 展示面同步 | `python scripts/gen_catalog.py --check` | 四处展示面 4/4 一致（**须跑写版再 `--check`**） |
| 6 | 指标派生 | `python scripts/sync_metrics.py --check` | 八面派生零漂移 |
| 7 | 站点断链 | `python scripts/check_site_links.py` | 含 HTML `src`/`href` 零断链 |
| 8 | 书稿空壳 | `python scripts/md_checker.py --all` | 0 空壳（历史重复版权页占位单独披露） |
| 9 | 公共内核单测 | `python -m unittest discover -s tests` | 8/8 通过 |
| 10 | 代码风格 | `python -m ruff check`（活跃公共脚本 + 单测） | 全净 |
| 11 | 标准引用 | `python scripts/check_standards.py` | 11/11 引用一致（告警级，不阻断） |

全量严格构建 `mkdocs build --strict` 由 CI 在 push 后跑一次（约 220 秒）；本地不反复重跑（约 23.5 分钟）。
图注刻度 ≤28 汉字见 `docs/BOOK_CONSTITUTION.md` §5.3.4；勘误与四锁见 §9.1/§9.3 与 `ERRATA.md`。

## 二、收尾顺序（著书结束必须逐项执行）

1. 改法源（唯一事实源，生成物零手改）
2. 跑生成器写版：`gen_catalog.py`（**写**，不是只 `--check`）→ `sync_metrics.py` → `wordcount.py --write`
3. 重渲品牌位图：`press/tools/render_assets.py`
4. 跑 `python scripts/check_all.py` 全绿
5. 同步账本：`CHANGELOG.md`、`commercial/STATUS.md`、当日 memory
6. 升版（须 CSA 明示）→ 提示 CSA 发布

> 漏跑 `gen_catalog.py` 写版会让 CI 的 `Check catalogue sync` 报 `OUT OF SYNC` 并阻断整条 Pages 部署。

## 三、CSA 发布决策打卡栏（手写，小诺不代填）

| 动作 | 授权状态 | 日期 / 凭证 | 备注 |
| --- | --- | --- | --- |
| commit | 待 CSA | | |
| push `main` | 待 CSA | | 触发 `Deploy MkDocs to GitHub Pages` |
| tag `v*` | 待 CSA | | 触发 `Publish to PyPI` |
| PyPI 发布 | 待 CSA | | OIDC Trusted Publishing，见 `HOW_TO_PUBLISH.md` |
| 站点 Pages 复核 | 待 CSA | | `curl` 带 cache-buster 核原始 HTML 与资源 |

现行基线（2026-12-24）：`nova-book 0.6.0`、102 部全部封版、5,734,472 汉字、ERRATA 零勘误。

## 四、季度复核排期（2026-12-24 由 CSA 授权小诺代定）

- **频率**：每季度首月 1 日 09:00（GMT+8），即 1/4/7/10 月 1 日；首次 **2027-01-01 09:00**（RRULE `FREQ=YEARLY;BYMONTH=1,4,7,10;BYMONTHDAY=1;BYHOUR=9;BYMINUTE=0`）。
- **动作**（只读核查 + 生成小结，工具链已就位）：`check_all.py` 11 项门禁 → `catalog.json`/`wordcount.json` 账实与 `ERRATA.md` → `standards_registry.json` 11 项标准现行版本（有新版仅如实记录、待 CSA 确认）→ 打卡栏与路线图 §6 → 线上首页带 cache-buster 复核 → 汇总小结追加当日 memory。
- **边界**：四锁生效，封版正文不做错字级以外改动；零 commit / push / tag / 升版 / PyPI / 站点发布，一切发布权归 CSA；发现漂移只报告、不代修不代推。
