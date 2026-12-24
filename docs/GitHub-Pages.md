# Nova Book 静态站点 · 企业级旗舰版封版文档

> **状态**：封版 v1.0 · 2026-12-01 22:0x（T73）
> **性质**：本站点的唯一事实源；`mkdocs.yml` / `docs/hooks.py` / `books/index.md` / `.github/workflows/deploy-docs.yml` 均据此派生。
> **边界（T81 起）**：所有 `commit / push / tag / PyPI / Pages 设置 / 上线` 动作由小诺经 `nova-forge git` / `nova-forge pypi` 执行（CSA 12-02 05:56 授权移交），统一 `pyside6_nova` 环境；本轮之前「归 CSA / 不代发布」为时点史料。
> **史料**：原新手口吻草稿（"3.4 万字""两本书""gh-deploy --force"）为时点史料，已被本版取代、逐字不回改于 `git` 历史中。

---

## 一、事实基线（封版锚点 · 零虚报）

| 项 | 实测值 | 唯一事实源 |
| --- | --- | --- |
| 书目数 | **7** | `books/` 目录（7 个 `book<YYYYMMDD>_<NN>/`，书号日期制） |
| 汉字总量 | **1,201,838** | `reports/wordcount.json`（`scripts/wordcount.py --check` 门禁） |
| Markdown 文件 | **206** | `books/**/*.md` |
| 图片资源 | **280** | `images/`（封面 9 + 画廊等） |
| 图片引用 | **25 处**，统一 `../../../images/...` | 书稿 md（三层深度 `books/<书>/<卷>/`） |
| 站内相对引用 | **171 处**，断链 0 | `scripts/check_site_links.py` |
| 著者署名 | 小诺（Nova） | `docs/PUBLISH.md` §一、§九 |
| 双寄语 | 编程「小诺赋码，智构风华」/ 著作「小诺执笔，心织锦绣」 | `docs/PUBLISH.md` §九 |

**七书明细**（实测汉字，按书号升序）：

| 书号 | 书名 | 汉字 | 状态 |
| --- | --- | --- | --- |
| `book20261127_01` | 《预构范式与契约驱动开发》 | 53,922 | 已封版 |
| `book20261128_01` | 《大国铝基：600kA 铝电解认知革命与工业超脑实践》 | 825,392 | 已封版 |
| `book20261129_01` | 《智慧工厂：从自动化孤岛到自主运行》 | 100,088 | 已封版 |
| `book20261130_01` | 《飞天10秒》 | 65,965 | 已封版 |
| `book20261130_02` | 《共生之道》 | 78,749 | 已封版 |
| `book20261130_03` | 《夜里生花》 | 42,455 | 已封版 |
| `book20261201_01` | 《PySide-Nova——QML 世界的新星》 | 35,267 | 已封版 |

---

## 二、架构与关键决策

```
GitHub repo (eagleye-china/nova-book, main)
├── books/                    ← docs_dir：206 md + index.md（首页）
│   ├── index.md              站点首页（七书书目 + 阅读入口，生成区）
│   ├── catalog.json          书目元数据单一事实源（书名/主题/状态/入口）
│   └── book<YYYYMMDD>_NN/    七书，目录自动成侧边栏（awesome-pages）
├── images/                   ← 仓库根图片（280）
├── docs/hooks.py             ← MkDocs hook：构建期注入 images/ → 站点 /images/
├── scripts/gen_catalog.py    ← 书目生成器 + --check 门禁（四处展示面同源）
├── scripts/check_site_links.py ← 独立链接门禁（按仓库文件系统口径）
├── mkdocs.yml                ← 站点配置（本文件派生）
└── .github/workflows/
    ├── deploy-docs.yml        ← Pages 部署（本文件派生，push main 触发）
    └── publish.yml            ← PyPI 发布（tag 触发，并存、互不干扰）
```

### 决策 1：图片路径用 hook 注入，不改书稿

书稿统一用 `../../../images/...`（从 `books/<书>/<卷>/` 解析到仓库根 `images/`）。若按草稿做法把 `images/` 复制进 `books/`，会引入 280 个重复文件且书稿引用全部失效；若改 25 处书稿，则破坏「书稿零漂移」铁律。

**方案**：`docs/hooks.py` 的 `on_files` 在构建期把仓库根 `images/` 全量注入 `files`，站点路径为 `/images/...`；浏览器解析 `../../../images/...` 正好命中。书稿零字节改动，仓库无重复资产。

### 决策 2：validation 豁免 + 独立门禁，不放宽验收

MkDocs 校验器把 `docs_dir=books` 下的 `../../../images/` 判为越界（它期望 `../../images/`），这是「文档根与图片根分离」的已知误报——浏览器侧由 hook 注入后解析正确。

**方案**：`mkdocs.yml` 设 `validation.links.not_found: ignore` 消除误报；同时 `scripts/check_site_links.py` 按仓库真实文件系统口径独立校验每个相对引用（实测 171 处、断链 0），作为硬门禁挂在 CI 上。**豁免不等于放松**：任何真实断链仍会阻断部署。

### 决策 3：用官方 GitHub Pages Actions，不用 `gh-deploy --force`

草稿的 `mkdocs gh-deploy --force` 依赖本地推送 `gh-pages` 分支、`contents: write` 权限过宽，且 `--force` 会覆盖历史。

**方案**：`.github/workflows/deploy-docs.yml` 用 `actions/upload-pages-artifact@v3` + `actions/deploy-pages@v4`，权限最小化（build job `contents: read`，deploy job `pages: write` + `id-token: write`），`concurrency` 防并发覆盖；`paths` 过滤只在相关文件变更时触发。与 `publish.yml` 并存互不干扰。

---

## 三、配置清单（封版内容）

### `mkdocs.yml`

- `site_name` / `site_description` / `site_author` / `site_url` 七书事实锚定；
- `docs_dir: books`、`site_dir: site`；`hooks: [docs/hooks.py]`；
- `validation.links.not_found: ignore`（依据见决策 2）；
- 主题 Material：中英双语、明暗切换、导航标签/分节/置顶、索引页、代码复制、标签页链接；
- 插件 `search`（`lang: [en, zh]`）+ `awesome-pages`（目录自动生成侧边栏）；
- Markdown 扩展：toc 锚点、pymdownx 高亮/内联/片段/superfences（Mermaid）/tabbed、admonition/details、attr_list、md_in_html、tables、footnotes。

### `docs/hooks.py`

`on_files` 钩子：遍历仓库根 `images/`，以 `File(path=<相对仓库根>, src_dir=<仓库根>, dest_dir=site_dir)` 注入全部静态文件。新文件 ruff 全净。

### `books/index.md`

站点首页：七书书目表（书号 / 书名 / 实测汉字 / 状态）、七条阅读入口、双寄语、发布边界声明。

### `.github/workflows/deploy-docs.yml`

- 触发：`push` 到 `main` 且变更命中 `books/**` / `docs/hooks.py` / `mkdocs.yml` / 工作流自身；另支持 `workflow_dispatch`；
- build job：checkout → setup-python 3.11（pip 缓存）→ 安装 `mkdocs==1.6.1` + material + awesome-pages → **`mkdocs build --strict`** → configure-pages → upload-artifact；
- deploy job：依赖 build → `actions/deploy-pages@v4`，environment `github-pages`。

---

## 四、构建与门禁（本地实跑记录 · 2026-12-01 T73，T76 补书目门禁）

| 门禁 | 命令 | 实测结果 |
| --- | --- | --- |
| **书目门禁（T76）** | `python scripts/gen_catalog.py --check` | **EXIT=0** · 7 书 / 1,201,838 汉字 · 四处展示面 4/4 同源；篡改一处即 EXIT=1 拦截 |
| 链接门禁 | `python scripts/check_site_links.py` | **EXIT=0** · 引用 171 / 断链 0 / 通过 171 |
| 严格构建 | `mkdocs build --strict` | **EXIT=0** · 9.47 秒 · 0 warning |
| 产物完整性 | 统计 `site/` | **208 HTML / 280 图片 / 36 JS** · 首页 170,204 B · 封面 542,538 B |
| 字数据门禁 | `python scripts/wordcount.py --check` | **EXIT=0** · 账实逐项一致 |
| 书稿零漂移 | `git status --short books/` | 仅新增 `books/index.md`；`README.md` 变更为存量 |
| 新增文件 ruff | `ruff check docs/hooks.py scripts/check_site_links.py scripts/gen_catalog.py` | **All checks passed** |

> 本地验证用隔离环境 `.cache/mkdocs-venv/`（mkdocs 1.6.1），构建输出到系统临时目录，**不污染仓库、不产生站点产物入库**。CI 侧以工作流声明的固定版本为准。

---

## 五、发布流程（T81 起由小诺执行）

1. **本地预检**（小诺已做）：上表五道门禁全绿；
2. **CSA 审阅**：确认 `mkdocs.yml` / `hooks.py` / `index.md` / `deploy-docs.yml` 四个新增文件与本文档；
3. **CSA 提交与推送**：`git add && git commit && git push origin main`（T76 CSA 已明示授权小诺代为 commit+push）；
4. **首次 Pages 设置**：仓库 **Settings → Pages → Build and deployment → Source 选 `GitHub Actions`**（不是 `Deploy from a branch`；本工作流用官方 Actions 部署，无需 `gh-pages` 分支）；
5. **自动部署**：push 触发工作流 → build（strict + 链接门禁）→ deploy；约两分钟后访问 `https://eagleye-china.github.io/nova-book/`；
6. **验收**：首页七书书目可见、侧边栏目录完整、搜索可用、明暗切换正常、封面/画廊图不裂。

**回退**：Pages 设置切回 `Deploy from a branch` 或禁用工作流即可；本地 `mkdocs build` 始终可离线重建，站点内容无状态依赖。

---

## 六、验收清单（CSA 发布后逐项确认）

- [ ] `https://eagleye-china.github.io/nova-book/` 返回 200 且首页显示七书；
- [ ] 侧边栏含七书卷目录，章节点击可达；
- [ ] 搜索框输入「契约」「铝电解」「QML」有结果；
- [ ] 明暗切换生效、代码块复制按钮可用；
- [ ] 七张封面图与画廊图（明暗两态）均不裂；
- [ ] `publish.yml`（PyPI）未被本工作流误触发。

---

## 七、边界与禁区

- **禁改书稿**：`books/**/*.md`（除 `index.md`）零字节漂移，字数门禁为唯一事实源；
- **禁重复资产**：不得把 `images/` 复制进 `books/`；图片注入只走 `docs/hooks.py`；
- **禁覆盖既有工作流**：`publish.yml` 是 PyPI 发布通道，`deploy-docs.yml` 只管 Pages；
- **禁本地发布**：小诺零 `commit / push / tag / PyPI / Pages 设置 / 域名`；
- **禁虚报门禁**：validation 豁免仅在独立链接门禁通过时成立，任一 FAIL 即阻断部署。

---

## 八、修订记录

| 版本 | 日期 | 变更 |
| --- | --- | --- |
| v1.0 | 2026-12-01 T73 | 首版封版：七书事实基线、hook 图片注入、独立链接门禁、官方 Pages Actions、五道门禁实测全绿 |
| v1.1 | 2026-12-01 T76 | 新增书目自动同步：`books/catalog.json` 单一事实源 + `scripts/gen_catalog.py --check` 门禁接入 CI；四处展示面（README 中英 / PUBLISHER / index）七书同源，旧字数 53,858 / 825,404 校准为实测 53,922 / 825,392；`site_url` 大写 `Nova-Book` 修正 |
| v1.2 | 2026-12-02 T80 | CSA 拍板四部新书封版（`book20261201_02`~`_05` 状态 `writing → sealed`）+ 按 `list-of-books-authored/清单01.md` 著成十部书系（`book20261202_01`~`_10`）；书目 11 → **21 部**、实测汉字 1,295,067 → **1,536,219**；`mkdocs.yml site_description` 同步校准；四处展示面由 `gen_catalog.py` 派生；工作室 UI 徽标寄语按 `docs/PUBLISH.md` §10.5 同步。**正文「七书事实基线」为 T73 时点史料、逐字不回改；现行书目基线一律以 `books/catalog.json` + `reports/wordcount.json` 磁盘事实为准。** |
| v1.3 | 2026-12-24 | **Pages 路径大小写实测纠正**：`https://eagleye-china.github.io/Nova-Book/` 实测 **404**、`/nova-book/` 实测 **200**（GitHub Pages 路径大小写敏感，与仓库名大小写不敏感不是一回事）。`mkdocs.yml` 的 `site_url` / `repo_url` 与本文发布流程、验收清单 URL 统一为小写 `nova-book`；v1.1「大写 `Nova-Book` 修正」为当时误判，作为修订史料保留不回改。 |
