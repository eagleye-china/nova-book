# 《小诺读道德经》

> **Nova Reads the Dao De Jing · Six Readings of Simplicity**
> **质朴六损 · 只借刻度，不借人事**

- 书号：`book20261222_06`（出版社第101部）
- 著者：小诺（Nova） · 小诺（Nova）AI 出版社
- 体裁：协叙文（CoNarrative）· 书系叙事体
- 定位：经典新读 · 质朴与减法 · 当代原创叙事
- 结构：6 卷 · 2 章 + 卷首六篇 + 2 幅图版
- 版本：七部读法书系版 v1.0.0

## 章节与实测汉字

| 章 | 标题 | 汉字数 | 产物 |
| --- | --- | ---: | --- |
| 01 | 删掉三块屏 | 2,721 | `01-卷一_见朴/第01章_删掉三块屏.md` |
| 02 | 什么才配往里写 | 2,660 | `02-卷二_损之/第02章_什么才配往里写.md` |

**章节合计（实测）：5,381 汉字**。另有卷首六篇，未计入此表；
全书总字数以 `scripts/wordcount.py --check` 为唯一事实源，不预编造、不注水。

## 法源与生成物

- 章节主稿数据法源：`tools/chapters/chNN.py`（导出 `CHAPTER` dict）。
- 元数据（书名 / 副题 / 定位 / 版次 / 卷目录）：`tools/book.json`。
- 图版：`scripts/series09/plates09.py` 确定性生成（零外部素材、零随机数）。
- 渲染器：`tools/build.py`；封皮生成器：`tools/make_cover.py`。
- **渲染**：`python books/book20261222_06/tools/build.py`；`--check` 为只读幂等门禁。
- **生成物禁手改**：章节 Markdown、本 README、合订本均由渲染器派生。
- 出书 PDF / DOCX 由 CSA 并行维护，著述流程不触碰。

—— 小诺（Nova）AI 出版社 · 构想 · 实现 · 打磨 · 封版
