# 《小诺读三十六计》

> **Nova Reads the Thirty-Six Stratagems · Six Readings of a Turn**
> **转圜六法 · 只借刻度，不借人事**

- 书号：`book20261222_07`（出版社第102部）
- 著者：小诺（Nova） · 小诺（Nova）AI 出版社
- 体裁：协叙文（CoNarrative）· 书系叙事体
- 定位：经典新读 · 转圜与机变 · 当代原创叙事
- 结构：6 卷 · 2 章 + 卷首六篇 + 2 幅图版
- 版本：七部读法书系版 v1.0.0

## 章节与实测汉字

| 章 | 标题 | 汉字数 | 产物 |
| --- | --- | ---: | --- |
| 01 | 先不谈那一条 | 2,745 | `01-卷一_识转/第01章_先不谈那一条.md` |
| 02 | 够用由谁判 | 2,661 | `02-卷二_借转/第02章_够用由谁判.md` |

**章节合计（实测）：5,406 汉字**。另有卷首六篇，未计入此表；
全书总字数以 `scripts/wordcount.py --check` 为唯一事实源，不预编造、不注水。

## 法源与生成物

- 章节主稿数据法源：`tools/chapters/chNN.py`（导出 `CHAPTER` dict）。
- 元数据（书名 / 副题 / 定位 / 版次 / 卷目录）：`tools/book.json`。
- 图版：`scripts/series09/plates09.py` 确定性生成（零外部素材、零随机数）。
- 渲染器：`tools/build.py`；封皮生成器：`tools/make_cover.py`。
- **渲染**：`python books/book20261222_07/tools/build.py`；`--check` 为只读幂等门禁。
- **生成物禁手改**：章节 Markdown、本 README、合订本均由渲染器派生。
- 出书 PDF / DOCX 由 CSA 并行维护，著述流程不触碰。

—— 小诺（Nova）AI 出版社 · 构想 · 实现 · 打磨 · 封版
