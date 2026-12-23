# Nova · AI 出版社 · 品牌资产包（`press/`）

<!-- AUTOGEN:BASELINE:BEGIN -->
> 账实随事实源自动派生：**一百零二部 · 5,720,432 汉字 · 101 部已封版 · 1 部著述中**（`python scripts/sync_metrics.py --check` 守门，禁手改数字）。
> 由 CSA「建文件夹 / 出横版 PNG 与书脊套系 / 接入 about 页」明示建立；13:2x 追加 CSA 拍板《庄子》封版，全套资产按全封版重渲。
> 本目录为出版社品牌资产的**单一收敛点**；`pyside-nova/lacks/` 下的 v1.0.0 手机版稿与 `NovaAI.png` 属史料，逐字不回改。
<!-- AUTOGEN:BASELINE:END -->

## 资产清单

<!-- AUTOGEN:ASSET_ROWS:BEGIN -->
| 文件 | 说明 | 规格 / 数量 |
| --- | --- | --- |
| `Nova-AI出版社-封面-v2.0.0.html` | 现行封面设计源（响应式：竖版 9:16 / 横版 16:9；13:2x 同版账实校准） | 单文件零外部依赖 |
| `Nova-AI出版社-封面-横版.png` | 由上述 HTML 经 Chrome 渲染的横版封面 | 2080 × 1172 |
| `Nova-书脊套系.html` | 102 部书脊陈列预览源（可离线打开 / 打印） | — |
| `Nova-书脊套系-合排.png` | 书脊合排陈列图 | 2608 × 2204 |
| `spines/NN-书名.svg` | 102 张独立书脊矢量稿（逐字竖排，不依赖 `writing-mode`） | 102 |
| `spines/NN-书名.png` | 102 张独立书脊位图（由各自 SVG 渲染，成对同源） | 102 |
| `about.md` | 站点 about 页的**逐字交付镜像** | 生效页为 `books/about.md` |
| `tools/render_assets.py` | 资产生成器（事实源驱动 / 可重跑复现） | ruff 全净 |
<!-- AUTOGEN:ASSET_ROWS:END -->

<!-- AUTOGEN:SHELF_NOTE:BEGIN -->
**书脊厚度映射**：`w = 34 + 76 × sqrt(实测汉字 / 最大实测汉字)`，一册一厚度；
第 02 部《大国铝基》825,392 字最厚，第 37 部《一身功夫》2,023 字最薄；101 部已封版 / 1 部著述中。
<!-- AUTOGEN:SHELF_NOTE:END -->

## 唯一事实源

<!-- AUTOGEN:SOURCES:BEGIN -->
- 书目与状态：`books/catalog.json`（102 册 / 101 `sealed`，1 部著述中）
- 逐部实测汉字：`reports/wordcount.json` → `source_total`，合计 **5,720,432**
- 著作寄语：`docs/PUBLISH.md` §10.1（中英双语四句，现行）；UI 同源 `src/nova_book/studio/bridge.py`
- 身份主色：pyside-nova `NovaTheme.primary` → `#5B6EF5`
- 站点地址：`mkdocs.yml` → `https://eagleye-china.github.io/Nova-Book/`
<!-- AUTOGEN:SOURCES:END -->

## 生成方式

```bash
python scripts/sync_metrics.py             # 口径同步（幂等）
python scripts/sync_metrics.py --check     # 漂移校验（门禁，应并入周巡）
python press/tools/render_assets.py        # 出图（内部先跑一次 sync）
```

依赖 Playwright + 系统 Chrome（`file://` 本地渲染、零网络）。脚本只读事实源，不硬编码书目与字数：
封面、书脊、站点首页、about、`mkdocs.yml`、本 README 里的**部数 / 总汉字 / 封版状态**统一由
`scripts/nova_metrics.py` 派生，改 `catalog.json` 或重跑 `wordcount.py` 后跑一次即全链更新。
`<!-- AUTOGEN:* -->` 区内禁手改（区外史料叙述不受影响）。

## 站点接入

- 生效页：`books/about.md`（新建；站点 `docs_dir: books`，awesome-pages 自动纳入导航）
- 构建钩子：`docs/hooks.py` 把仓库根 `images/` 与 `press/` 注入站点静态资源；`.md` / `.py` 为交付镜像与工具源码，**不注入**
- 图片引用用相对路径 `../press/...`，兼容 GitHub Pages 子路径部署；断链由 `scripts/check_site_links.py` 按仓库真实文件系统校验
- `press/about.md` 与生效页逐字一致；副本内相对链接按**生效页口径**解析（副本本身不参与站点构建）

## 边界（如实）

- 已随本轮入库（`commit / push` 到 `origin/main`）；`push main` 命中 `books/**` / `docs/hooks.py` 会触发 `deploy-docs.yml` 自动重建 Pages 站点，此为入库连带效果。**未重打 tag / 未 PyPI / 未升版**，按「升版先挂账」继续挂账。
- 《庄子》经 CSA 12-02 13:2x 拍板 `status=sealed`，22 部全部封版；「封神既定」为品牌立意、非状态声明。
- 站点首页 `books/index.md` 头部旧文案（「七部曲 / 1,201,838 / 小诺执笔，心织锦绣」）与「发布归 CSA」旧口径已于本轮校准，销号。
