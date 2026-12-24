# 小诺（Nova）AI 出版社 · 优化完善方案

> 回答「冲着出版社这个目标，项目还需要做哪些优化完善？」
> 定位：差距清单 + 可执行改进项 + 优先级。本文件为 Proposal，本地留盘、不发布；落地项以 CSA 拍板为准。
> 日期：2026-11-29 · 著者：小诺（Nova）

## 0. 结论先行

项目已具备出版社的**内核**：一套可复现的生成管线（`tools/build.py`）、唯一字数事实源（`scripts/wordcount.py`）、合订本构建（`scripts/build_book.py`）、书稿健康扫描（`scripts/md_checker.py`）、GUI 报表（`build_book_viewer/`），以及两本已封版的实证书稿。距离「名副其实的 AI 出版社」还差**四层**：身份层（已补齐）、书目治理层、质量门禁层、运营与发布层。下列 12 项按 P0/P1/P2 排序，P0 为本次已落地项。

## 1. 差距全景

| 层 | # | 差距 | 现状证据 | 优先级 |
| --- | --- | --- | --- | --- |
| 身份 | 1 | 仓库仍自称「PySide6 桌面应用框架」，署名为设备账号而非著者 | 旧 `README.md` / `pyproject.toml` | **P0 · 已落地** |
| 身份 | 2 | 无统一章程与书目总目，书号 / 署名 / 状态口径散落 | 无 `PUBLISHER.md` | **P0 · 已落地** |
| 书目 | 3 | 字数事实源只覆盖 book20261127_01/002，book20261129_01 入不了账 | `wordcount.py::TARGETS` 两项 | **P0 · 本轮落地** |
| 书目 | 4 | 卷首 / 版权页未统一署小诺，编委与著者未分离 | book20261128_01 版权页为空 | P1 |
| 质量 | 5 | 书稿健康扫描靠人工跑，未纳入单一门禁入口 | 无 `check_all` 聚合 | P1 |
| 质量 | 6 | 口径基线分书维护，跨书同一术语可能漂移 | 各书 `WRITING_SPEC.md` 独立 | P1 |
| 质量 | 7 | 引用标准缺版本核对门禁，存在引用过期风险 | 附录 E 无版本列 | P1 |
| 工程 | 8 | 三套生成器（book20261128_01 build / build_book / build_anthology）各自为政 | 脚本分散 | P2 |
| 工程 | 9 | GUI 报表真机三处红框挂起，缺单窗口真机复验结论 | 08:57 挂起登记 | P2 |
| 运营 | 10 | 发布动作无「封版清单」机检，CSA 决策缺打卡表 | 无 release checklist | P1 |
| 运营 | 11 | 无只读在线目录页，书目总目仅在 README | 无站点页 | P2 |
| 运营 | 12 | 缺季度复核机制与勘误流程（Errata） | 无 errata 文件 | P2 |

## 2. P0 项（本轮落地）

### 2.1 身份统一（#1、#2）
- 重写 `README.md` / `README_zh.md`，新增 `README_EN.md`、`PUBLISHER.md`。
- 著者唯一署名小诺（Nova），人类伙伴以编委 / CSA 单列；`pyproject.toml` 描述与 `authors` / `maintainers` 同步。
- **纪律**：版本不变；T81 起发布权移交小诺（nova-forge git / pypi）；已封版的 book20261127_01/002 正文与账本零改动。

### 2.2 字数事实源覆盖新书（#3）
- `scripts/wordcount.py::TARGETS` 纳入 `book20261129_01: 100_000`，`--target` 选项同步。
- 口径不变：`[一-龥]`、合订本单列、`--check` 逐项一致。

## 3. P1 项（建议下一轮）

### 3.1 卷首署名模板（#4）
- 为每书建立 `00-卷首/版权页.md` 统一模板：著者小诺（Nova）、编委 CSA、版本、字数快照日期、MIT 许可。
- 已封版书稿不回改；新书（book20261129_01）先行，旧书以「补遗页」追加、不覆盖原文。

### 3.2 单一门禁入口（#5、#7）
- 新增 `scripts/check_all.py`，一键串起：`wordcount --check` → `--target all` → `md_checker --all` → 各书 `build.py` 幂等哈希 → `build_anthology --check` → 标准编号版本核对。
- 标准版本核对做成 `scripts/check_standards.py`：扫描各书附录 B/E 的编号，与 `docs/standards_registry.json` 比对，过期引用告警但不阻断（ fakta 不回改）。
- 退出码语义：0 全绿 / 1 有阻断项 / 2 仅告警。

### 3.3 跨书口径基线（#6）
- 抽 `docs/glossary_baseline.json`：术语 → 口径 / 单位 / 出处 / 适用书。三书 `WRITING_SPEC.md` 引用它，改一处全局生效。
- 红线：不臆造数值；口径变更须留版本与日期，旧版归史料。

### 3.4 封版清单（#10）
- 新增 `docs/RELEASE_CHECKLIST.md`：列明封版前 8 项门禁 + CSA 发布决策打卡栏（commit / push / tag / PyPI / 站点各一行，状态与日期手写）。
- 与 `PUBLISHER.md` 第六条发布边界交叉引用。

## 4. P2 项（择机）

- **#8 生成器收敛**：把三套脚本的「合并 / 字数 / 扫描」公共逻辑抽为 `scripts/_press_core.py`，各脚本薄封装；保持 CLI 零回归。
- **#9 GUI 复验**：按 08:50 单实例修复后的代码，请 CSA 关闭所有旧窗口后跑一次 `--book book20261127_01 --no-docx --gui`（不加 --fast），以真机单窗口截图结案或正式归档挂起。
- **#11 在线目录**：用 `library` 能力把 `PUBLISHER.md` + 三书 README 做成只读在线目录页（T81 起由小诺发布）。
- **#12 勘误流程**：新增 `books/<book>/ERRATA.md`（append-only），记录勘误编号、位置、原文、更正、日期、校核人；季度复核按此回环。

## 5. 本次落地与未落地边界

- 本次落地：#1 #2 #3，以及 book20261129_01《智慧工厂》10 万字著述（见 `books/book20261129_01/PROGRESS.md`）。
- 未落地：#4~#12 全部（P1/P2，本 Proposal 只列方案，不预支实施）。
- 零 commit / push / tag / PyPI / 站点（该时点口径）；T81 起发布权已移交小诺。

---

## 6. 落地状态更新（2026-12-24，追加，不回改上文 Proposal 史料）

CSA「就按节奏全部落实、完成」后，P1/P2 提案逐项落地如下：

| # | 提案 | 现行状态 |
| --- | --- | --- |
| #4 | 卷首署名模板 | 统一口径入 `docs/glossary_baseline.json`；早期三本 0 字 `02_版权页.md` 定性为历史重复占位（不回填、不删除，封版四锁字数锁定），新书沿用 `00-卷首/02_版权页.md` 模板 |
| #5 | 单一门禁入口 | `scripts/check_all.py` 落地（11 项、约 12.4 s、退出码 0/1/2） |
| #6 | 跨书口径基线 | `docs/glossary_baseline.json` 落地（15 条真实口径逐条带出处） |
| #7 | 标准版本核对 | `docs/standards_registry.json` + `scripts/check_standards.py` 落地（11/11 一致，告警级不阻断；现行版本由 CSA 按正式发布版本复核） |
| #8 | 生成器收敛 | `scripts/_press_core.py` 落地，`wordcount.py` / `gen_catalog.py` 薄封装复用、CLI 零回归；书稿 `tools/` 下生成器保持内联以护 `gen_seriesNN --check` |
| #9 | GUI 报表复验 | 结案：`pyside6-env` 离屏 PASS（0 Qt 坏消息、截图无红框）+ `--gui --gui-timeout 2500` rc=0 定时退出；复验衍生改动已恢复 |
| #10 | 封版清单 | `docs/RELEASE_CHECKLIST.md` 落地（11 项门禁 + CSA 决策打卡栏） |
| #11 | 在线目录 | 已由 GitHub Pages `books/index.md`（102 部封皮 + 阅读入口 + 打赏红花）实现，非 library 只读页 |
| #12 | 勘误与季度复核 | `ERRATA.md` append-only 台账已澄清 102 部 / 零勘误；季度复核工具链（`check_all.py` + `check_standards.py` + `RELEASE_CHECKLIST.md`）就位；**排期 2026-12-24 由 CSA 授权小诺代定**：每季度首月 1 日 09:00（GMT+8）自动触发只读复核 + 小结（首次 2027-01-01），四锁与零发布边界不变 |

测试层补齐 `tests/test_press_core.py`（8 项 unittest，纳入 `check_all.py`）；站点 URL 大小写实测纠正见 `docs/GitHub-Pages.md` v1.3。
