# 小诺工作室 · Nova Studio

> 小诺（Nova）AI 出版社的桌面操作台。**著者唯一署名：小诺（Nova）**；编委 / 发布：CSA。
> 把散落在 CLI 里的能力聚合成「看得见、点得动、零编造」的 GUI。

> **【现行口径注记 · 12-04】** 本文件为开发过程实录，下列当时记录逐字保留为史料，读时以本注记为准：
> - 文中「147 类型 / 指纹 `9966483dda5a53c4`」为 **1.11.0 时点**冻结面；现行已重锚为 **`1.18.0` / `175` 类型 / 指纹 `86e9e6c9ec4a09c0`**（Quasar 2.36.0 对标 additive 补齐，破坏性 0）。
> - 文中「③ 出书二次确认后 `build_book`」为 20:4x 之前旧行为；现行出书为**点按钮立即执行、只写本地生成物**（零发布动作）。编书指令单的 `NovaDialog` 二次确认下单仍保留，两处「二次确认」不可混读。
> - 文中「七张截图 / `resources/images/` qrc 缩略副本 / 含 3 张轮播缩略图」亦为当时口径；现行截图十张、qrc 缩略层与封面别名已物理删除，qrc 仅余 6 项固定图标 / 头像走内存资源。

## 1. 包布局（src layout）

```
nova-book/
  src/nova_book/
    __init__.py
    main.py
    studio/                     ← 工作室包（本目录）
      __init__.py
      main.py                   启动入口 / StudioFacade / 应用图标
      bridge.py                 纯 Python 数据桥（唯一事实源）
      verify_studio.py          离屏自检 + 七张截图
      make_icons.py             徽标 PNG / ICO 生成器
      make_covers.py            封皮派生器（绘 images/ 全尺寸母版 → qrc 缩略）
      resources_rc.py           pyside6-rcc 编译产物（qrc，禁手改）
      qml/
        qmldir                  StudioTheme 单例声明
        StudioTheme.qml         工作室专属暗色（唯一法源）
        Main.qml                主窗口（六区一桥 + 抽屉侧栏）
        OverviewPage.qml  ShelfPage.qml  ToolbenchPage.qml
        LedgerPage.qml    AboutPage.qml  CommandPage.qml
    resources/
      icons/                    徽标矢量源 + 派生 PNG / ICO
      images/                   UI 轮播 qrc 缩略副本（480×640，make_covers.py 派生，禁手改）
      resources_rc.qrc          Qt 资源清单（含 3 张轮播缩略图）
  images/                       ← 书籍资产：cover<YYYYMMDD>_<NN>.png 全尺寸原图（1536×2048）+ 2 张 _02 备用
  directives/                   ← 订书台：order<ts>.md / registry.json / work/<order_id>/（见 §3 末）
  scripts/                      ← CLI 工具链，**保留在仓库根**（见下方目录边界）
```

迁移口径：`nova-book/studio/` → `nova-book/src/nova_book/studio/`。入口用 `__package__`
双模式导入（坑位 66：无 `__main__.py`、禁 `try/except` 吞导入错），包模式与脚本模式都能跑。

### 目录边界（约定 · 11-29 定）

**`scripts/` 不移入 `src/nova_book/`。** src 布局针对的是「可导入的运行时包」，
不是「工具脚本」：

| | 归属 | 理由 |
| --- | --- | --- |
| `studio/` | `src/nova_book/studio/` | 应用包：有 `__init__.py`、console script 入口、QML / qrc 随包分发 |
| `scripts/` | 仓库根 `scripts/` | CLI 工具链：以 `python scripts/xxx.py` 直接调用，不是可导入模块；setuptools `packages.find where=["src"]` 也不该把构建脚本打进发行包 |

硬证据（磁盘事实）：全仓 60+ 处引用 `scripts/`，含三语 `README*`、
`PUBLISHER.md`、`docs/PUBLISH.md`、`docs/AI_PUBLISHER_ROADMAP.md`、`bridge.py::SCRIPTS_DIR`
与 5 个门禁脚本路径，以及 **book20261128_01 正文、book20261129_01 附录 F、两部合订本里已封版的命令行**。
这些是已封版史料，铁律「史料不回改」——物理迁移必然造成账实不符。

结论：**studio 迁入 src、scripts 留根，两者不矛盾**。若将来确需统一，须另立专项
逐处校准史料与门禁，不在本次范围。

## 2. 运行

```bash
cd nova-book
set PYTHONPATH=src                      # Windows；POSIX 用 export PYTHONPATH=src
python -m nova_book.studio.main         # 启动工作室（默认暗色）
python -m nova_book.studio.main --verify      # 离屏自检 + 七张截图
python -m nova_book.studio.main --dump-data   # 只打印注入 QML 的数据快照
nova-studio                             # 安装后的 console script（见 pyproject.toml）
```

亦可直接 `python src/nova_book/studio/main.py`（脚本模式，自动探测 pyside-nova 的 src）。

## 3. 专属暗色（默认）

- `qml/StudioTheme.qml` 是**工作室专属暗色的唯一法源**：深墨蓝表面层级
  （`bg #0A0E16` / `sidebar #10151F` / `topbar #121826` / `footer #0E1320`）
  + 品牌青 `#4FC3F7`（品牌青 201° 的暗色态）+ 星芒靛紫。
- 分工：`NovaTheme` 管库组件与设计令牌（几何 / 字阶 / 语义色 / AA 兜底），
  `StudioTheme` 只管工作室框架层表面与品牌；**不复制、不劫持库组件色**。
- `Main.qml` 的 `Component.onCompleted` 里 `NovaTheme.setDark(true)` +
  `StudioTheme.setDark(true)`，启动即暗色；**右上角主题按钮** `toggleTheme()` 同步切换两者，
  亮色仅作对照。自检断言 `NovaTheme.isDark / StudioTheme.isDark` 默认均为 `true`。

### 跨窗口约定：亮/暗切换按钮常驻右上角（11-29 拍板）

**以后每个窗口都有此按钮，并且都放在右上角。** 这是工作室的布局约定，不是一次性改动：

- 位置：窗口顶栏 `RowLayout` 的**最右端**（当前在「三书…」「达标…」两个胶囊之后），
  与 `NovaIcon` 星芒图标成对出现；`objectName` 为 `themeToggle` / `themeToggleIcon`。
- 侧栏左下角**不再放**该按钮，只保留 `主题 · 右上角` 指针文字，避免两处重复入口。
- 自检机检：`themeToggle` 全局唯一实例、父级为顶栏（宽 > 600）、`x` 落在顶栏右半区，
  且点击后 `亮色 ↔ 暗色` 文案与 `NovaTheme.isDark` 同步翻转（随后复原默认暗色）。
- 主题切换统一走 `win.toggleTheme()` → `NovaTheme` + `StudioTheme` + `studio.setDark(bool)`
  三处同源，系统标题栏一并同步（坑位 86）。新开窗口复制这一组即可，不要再另立入口。
- **系统标题栏同步（坑位 86）**：QML 只能改客户区，Windows 原生标题栏由 DWM 绘制。
  `main.py::set_titlebar_dark()` 用 `DwmSetWindowAttribute(DWMWA_USE_IMMERSIVE_DARK_MODE)`
  在启动即置暗；`StudioFacade.setDark(bool)` 是 QML `toggleTheme()` 的统一同步入口，
  切亮色时还原。非 Windows / 离屏平台静默跳过，自检断言不抛异常。

### Dogfooding · 用自己的组件（11-29 CSA 定名）

**是的，业界就叫 Dogfooding（"吃自己的狗粮" / Eating your own dog food）**：自家做的东西
自家先用，在真实使用场景里验收、暴露问题、反哺打磨，而不是只在演示里摆着看。
这就是咱们此前「库组件优先 / 自己先用」那条约定的正式名字，`bridge.py::press_manifest()`
与「关于」页同源登记。工作室是这套约定的第一个用户。

工作室自己就是这套约定的第一个应用：基础控件零手搓，全部取 pyside-nova——
`NovaCard` / `NovaCardSection` / `NovaMarkdown` / `NovaChip` / `NovaBtn` /
`NovaScrollArea` / `NovaScreen` / `NovaTheme` / **`NovaIcon`** / **`NovaField`** /
**`NovaInput`** / **`NovaCheckbox`** / **`NovaCarousel` + `NovaCarouselSlide`** /
**`NovaRow` + `NovaCol`**（17:47 表单 12 栅格）/ **`NovaDialog`**（19:22 二次确认，见 §3 末）。
指挥中心的整张表单就是 `NovaField + NovaInput` 组合，没有手搓一个输入框；
三行报表全部走 `NovaMarkdown`；「封皮首创」勾选框走 `NovaCheckbox`、
封皮图片轮播走 `NovaCarousel`（CSA 16:12 新增，见 §5.1）。

### 组件品质阶梯 · CARF → C 天花板（11-29 CSA 定调）

> **每个组件都没有封版，常驻打磨期。** 品质一路爬到 **C 天花板**：

| 阶 | 读音 | 含义 | 检验 |
| --- | --- | --- | --- |
| ① 能用 | — | 功能成立、契约可解析 | 静态门禁 / API 冻结面零漂移 |
| ② 好用 | **hǎo**（三声） | 顺手、不别扭、布局不塌陷 | 真机截图 / 六维观感与友好度 |
| ③ 好用 / 喜欢用 | **hào**（四声） | 愿意用、乐于用、有质感 | CSA 真机「真漂亮」验收 |

- **CARF → C 天花板**：构想(C) · 实现(A) · 打磨(R) · 封版(F) 里，组件**不进 F**，
  打磨发现问题就回到 C 重新校准标准，一轮轮把 C（天花板）顶得更高 → 螺旋上升。
- **与「封版」不矛盾（账实校准）**：`v1.11.0` / `v0.6.0` 的 tag 与发布是**发行节奏**
  （版本快照，归 CSA）；这里的「不封版」说的是**组件品质永不宣布完工**。版本可发布、
  组件继续打磨 —— 近几轮回去打磨 `NovaCard` / `NovaCardSection` / `NovaField` 就是实证：
  纯内部实现改动，147 类型公共面零漂移。
- **本轮的阶梯实证**：① 能用＝三行各自跑通门禁；② 好(hǎo)用＝真机截图发现 ① 编书行
  228px 裁掉「要求描述」和按钮 → 按内容把行高提到 294px、去掉逐项 hint、示例并入指令单；
  ③ 好(hào)用＝三行各自就近出 Markdown 报表，开门见山、动线最短。

功能图标（顶栏当前工作区与主题切换、工具台 5 个门禁、指挥中心指令 / 设施 /
8 项设施清单）由 `NovaIcon` 的 **SVG path 通道**渲染：`Main.qml::iconPaths` 是唯一法源
（12 键），`|0 0 24 24` 直出，不经 `mdi:` / CDN、不依赖 `NovaTheme.iconLocalRoot`、
不新增图标文件，离线可用且绕开 `Image` / `MultiEffect` 渲染链（坑位 49）。
工作室徽标是专属品牌资产，仍按坑位 85 用 `Image` 承载 qrc 资源，两者分工不混。

### 回过头打磨库组件（11-29 · 不缘木求鱼）

真机总览四个统计卡片出现「白色圆角块遮住文字左半」的重叠后，先按铁律做运行时诊断，
结论是**组件自身契约问题，不是应用层布局写错**：

- 实测：`NovaCard` 内容槽是 `Column { anchors.fill: parent }`，定位器**不给 children
  传导宽度**；`implicitHeight: body.implicitHeight` 对 `anchors.fill` 的内容恒为 `0`
  （几何探针实测 `w=360 h=0`）。于是每个页面都被迫手写
  `Item { width: card.width; height: card.height }` 双层包装——这正是「缘木求鱼」的证据。
- `NovaCard` 还挂了 `MultiEffect { source: root; shadowEnabled }` 阴影层；Qt 6.12 下
  `MultiEffect` 不可用（坑位 49），且 `source: root` 会把内容层一并纳入离屏纹理，
  是真机偏移色块的最大嫌疑（**离屏无法复现**，属真机渲染路径差异，待真机复验）。
- 已回去打磨 `pyside-nova` 的 `NovaCard.qml`：移除 `MultiEffect` 阴影层，
  `elevation` 改由 1px 描边 + 边框色阶表达；头注释与实现一并校准（账实相符），
  并重跑生成器链 `gen_component_list.py` / `gen_apidocs.py`。
  **API 冻结面零漂移**：`check_api_freeze.py` 通过「147 类型零漂移 · 命名红线 0 违规
  · 清单指纹 `9966483dda5a53c4` 不变」。生成物 `docs/ai/api/Nova.Controls.NovaCard.json`
  等由生成器链同步写入（非手改），AI 包指纹 `e24ab7beaabed1a1 → fc36fcd02fc3fea2`
  属预期变化，史料 `SESSION_HANDOFF.md` 不回改。
- **不擅自改公共契约**：内容槽自动宽度传导若作为公共 API 变更，会动 147 面、需升 minor
  重签（归 CSA）。动态 `Qt.binding` 方案实测在隐藏页出现 `-48` / `0` 异常宽度，
  已回退，不引入未验证机制。
- **CardSection 账实相符（11-29 二轮）**：上一轮 README 声称「按库约定用
  `NovaCardSection` 组织内容」，但磁盘上 7 处卡片**全部**是手写
  `Item { width: card.width; height: card.height }` 双层包装，零处使用 —— 属账实不符。
  本轮探针实测：`NovaCardSection` 内部 `Column` 定位器只有隐式高度，子项
  `anchors.fill` 会拿到 `h=0`（`layA5 h=0`），所以无法直接承载撑满型内容 → **回去打磨
  `NovaCardSection.qml`**，给内部 `column` 补 `height: root.height - pad*2`（纯内部实现，
  不新增公共成员）。打磨后 `layA5 h=150` 撑满正常、静态分区（A3/A4）无回归，
  工作室 7 处手写包装全部替换为 `NovaCardSection`（`CommandPage` 3 +
  `OverviewPage` 2 + `ToolbenchPage` 2），自检机检「静态 7 处 / 手写包装 0 处 /
  运行时实例 ≥3」。
- **输入框打磨（11-29 二轮）**：亮色截图里输入框扁平、灰、三层文字。诊断分两层：
  ① 应用层把 `label` + `shadowText` + `hint` 三重文字叠在一个 `dense` 输入框上 →
  改为 `standout + rounded`、去 `dense`（28px→40px）、去冗余 `shadowText`，
  并排成 2 列网格；② 组件层 `NovaField._border` 错用装饰线 `outline`（亮色 `#E3E5EB`
  约 1.2:1，几乎隐形），改用专门的控件边界 `outlineStrong`（AA 3:1），并给浮动 label
  补 notched outline 缺口。两处均为纯内部实现 / 应用侧用法，**不动公共契约**。

### 卡片分区与输入框（11-29 二轮 · 回去打磨库组件）

| 打磨点 | 文件 | 性质 | 冻结面 |
| --- | --- | --- | --- |
| `column.height` 跟随 root，Section 可撑满 | `pyside-nova/NovaCardSection.qml` | 纯内部实现 | 零漂移 |
| `_border` 由 `outline` 改 `outlineStrong` | `pyside-nova/NovaField.qml` | 纯内部实现 | 零漂移 |
| 浮动 label 缺口（notched outline） | `pyside-nova/NovaField.qml` | 纯内部实现 | 零漂移 |
| 7 处手写包装 → `NovaCardSection` | 工作室 3 个 QML 页 | 应用侧 | — |
| 输入框 `standout + rounded` / 去 dense / 去 shadowText | `CommandPage.qml` | 应用侧 | — |

`check_api_freeze.py` 复跑通过：**147 类型零漂移 · 命名红线 0 违规 ·
清单指纹 `9966483dda5a53c4` 不变**；生成器链 `gen_component_list.py` /
`gen_apidocs.py` 同步重跑（生成物非手改）。

**芯片互斥（应用侧误用，非组件缺陷）**：亮色截图报表 chip 变空心框，实测是工作室把
`NovaChip` 的 `filled` 与 `outlined` 两个互斥开关同时打开 —— `color` 优先级
`outlined > filled`（透明底）而 `_fg` 只看 `filled`（白字），亮色下白字落白底即隐形。
按「不缘木求鱼」不动库，改为两页统一 `setChip(...)` 保证 `filled / outlined` 恒互斥
（垂直三行后 `CommandPage` 的 chip 有三个，`setChip` 泛化为传入 chip 对象），并加自检断言。

**15:04 账实校准**：`CommandPage` 的三个状态标签已改为右边缘**竖排状态条**
（不再是 `NovaChip` 实例，但同样遵守 `filled / outlined` 恒互斥、`setChip(...)` 统一切换）；
`NovaChip` 仍在 ② 行三书「达标 / 未达标」标签与顶栏徽章中使用。两页 `setChip(...)` 的
静态断言不变，新增「三竖条右侧对齐 / 竖长比 / y 递增 / 运行时互斥」四条运行时断言。

**本轮增量账实校准（11-29 垂直三行后）**：上述「静态 7 处 / 手写包装 0 处」是**上一轮
史实**，不回改。本轮垂直三行给三行各加了一张独立 `NovaCard` 报表卡，每张同样用
`NovaCardSection` 组织 → 现行磁盘为**静态 10 处**（`CommandPage` 6 + `OverviewPage` 2
+ `ToolbenchPage` 2）、手写 `Item` 包装仍 0 处、默认首页运行时实例 7 个。自检机检同步
改为「≥7 处 + 手写包装 0」，与账实一致。

### 左侧导航抽屉与表单 12 栅格（CSA 17:47 · 库组件优先）

**CSA 三问**：① 左侧矩形框（侧边栏）能不能像抽屉一样收起；② 参考 Nova-Forge
截图加一个「收起配方库」式样的按钮；③ 表单方框里布局丑陋，库里有
`NovaGridLayout` 吗、Quasar `Grid Gutter` 对应组件完现了吗。

**先给结论：库里没有名为 `NovaGridLayout` 的组件。** 但 Quasar Flex Grid
（`row` / `col-*` / `offset` / `gutter`）对应的能力，pyside-nova **已完现并冻结进
1.11.0 的 147 类型面**，只是分散在多个组件里、没有一个叫这个名字的聚合件：

| Quasar Flex Grid 概念 | pyside-nova 对应 | 关键属性 |
| --- | --- | --- |
| `row` + `gutter` / `justify` / `align` / `wrap` | **`NovaRow`** | `spacing` / `justify`(start·center·end·between) / `align`(top·center·bottom) / `wrap` |
| `col-*-n` / `offset-*-n` / `q-gutter-*` | **`NovaCol`** | `cols`(12 栅格，默认 12) / `offset` / `gutter` |
| 自适应列数 / 断点 | **`NovaFlexLayout`** / **`NovaResponsive`** | `columns` / `gap` / `layoutChanged(int columns)` |
| 抽屉 / 侧栏 / 整体壳 | **`NovaDrawer`** / **`NovaSidebar`** / **`NovaLayout`** | `side` / `size` / `mini` / `miniWidth` / `overlay` / `breakpoint` / `autoCollapse`；`sidebarSize` / `sidebarCollapsed` / `sidebarToggled(bool)` |
| 间距 / 卡片网格 / 多栏 | **`NovaSpace`** / **`NovaCardGrid`** / **`NovaThreeColumn`** / **`NovaDualSide`** | — |

所以本轮**不新造组件、不动 pyside-nova 源码**（147 类型零漂移、指纹
`9966483dda5a53c4` 不变），而是把应用侧用法换到已有的库组件上：

- **① 抽屉收起（`Main.qml`）**：左侧导航由固定 220px 改为
  **220px 展开 ↔ 48px 收起**。`property int sidebarWidth` 是普通属性（附加属性
  `Layout.preferredWidth` 不能挂 `Behavior`），配 220ms `NumberAnimation`；
  `toggleSidebar()` 一处切换 `sidebarCollapsed` 与 `sidebarWidth`。
  展开态是完整 `ColumnLayout`（徽标 + 6 个 `NovaBtn` 导航 + 账本状态），
  收起态是 48px `Column` 图标窄条（星芒徽记 + 6 个 `NovaIcon`，带 `ToolTip`、
  点击仍能切页）。两态 `visible` 互斥，收起让出的水平空间全数给工作区。
- **② 顶栏折叠按钮**：顶栏 `RowLayout` **最左端**新增 30×30 圆角方块
  （`objectName: sidebarToggle`），对齐 nova-forge「收起配方库」的
  分栏图标样式 —— 空心方框 + 左侧实心竖条，收起/展开态换色 + 悬停 `ToolTip`
  「收起导航 / 展开导航」。与右上角主题按钮各占一端，互不干扰。
- **③ 表单 12 栅格（`CommandPage.qml`）**：原生 `GridLayout` 整块替换为
  **3 行 `NovaRow` + 5 个 `NovaCol`**（`cols: 6/6/6/6/12`、`gutter: 6` 作列间距，
  行高 56 = 输入区 44 + 上下各 6）；第 3 行 `cols: 12` 整行。
  5 个 `NovaInput` 统一 **`stackLabel: true`**（`NovaField` 已有属性，label 恒浮起）
  —— 修掉「`著者` 有值 → label 浮起、其余空值 → label 居中」造成的框高
  `implicitHeight` 不一致，即 CSA 批注的「高低不平」。截图实证 5 框等高、
  label 全在上沿。

**为什么没直接用 `NovaDrawer` / `NovaLayout` 重构整页**：`NovaDrawer` 内部含
`MultiEffect`（Qt 6.12 不可用，坑位 49），且切到 `NovaLayout` 会牵动六页整页架构；
本轮只需「一个窗口的侧栏收起」，用应用侧普通属性 + `Behavior` 是最小改动面。
库的抽屉 / 布局组件仍在 147 面里，供后续整壳重构时取用（组件不封版、持续打磨）。

**自检固化**：静态机检抽屉三对象 + 折叠按钮 + `Behavior` / `NovaRow` 3 ·
`NovaCol` 5 · `stackLabel: true` 5 · 原生 `GridLayout` 0；运行时实证
`220 → 48 → 220px`、两态互斥、收起态仍可切页、并复原展开态（退场不留残影）；
新增第六张收起态截图 `studio_sidebar_collapsed.png`。

### 订书单流水线（CSA 11-29 19:22 · 编撰书籍指令逻辑）

**CSA 原设想**：点「下达编书指令」→ 弹 `NovaDialog` 显示 md → 点确定 →
`orderYYYYMMDDhhmmss.md` 落到 `directives/` → 小诺监视目录 → 发现新订单 → 登记、著书。

**优化细化后的六段流水线**（原设想成立，补上工程上必须的可靠性与边界）：

| 段 | 动作 | 细化点 |
| --- | --- | --- |
| ① 预览 | `buildDirective()` 生成指令单 md + **要素快照** | 快照避免「对话框期间表单被改」导致预览与下单内容不一致 |
| ② 二次确认 | `NovaDialog.show()`，`contentDelegate` 塞 `NovaMarkdown` 显示 md | 默认焦点落「返回修改」防误按 Enter 下单；`ok`「确定并下单」/ `cancel`「返回修改」；取消 / ESC / 点遮罩**一律零落盘**；`api` 程序化关闭不改报表（供自检安全收框） |
| ③ 落盘 | `studio.placeOrder(...)` → `directives.py::write_order` | **原子写**（`*.tmp` → `os.replace`，防监视器抓半截）；秒级命名**同秒冲突追加 `_2`** 绝不覆盖；文件含 `json` 机器契约块 + `<!-- end of order -->` 结束标记 |
| ④ 监视 | `QFileSystemWatcher` 监视 `directives/` + 订单文件 | 启动补齐未处理订单；**220ms `QTimer` 去抖**；完整性校验（缺结束标记 / 契约块 → 拒解析，等下一次变更，上限 5 次） |
| ⑤ 登记 · 著书 | `registry.json` 单一法源状态机 `pending → registered → drafted → done` | **幂等**：已 `done` 不重复登记 / 重复著书；后台线程处理，`QueuedConnection` 排回主线程 emit（与门禁同纪律，坑位 77） |
| ⑥ 回报 | `orderFinished(oid, md, ok)` → `Main.qml` 分流 → ① 行 `NovaMarkdown` | 回执含订单号 / 状态 / 产物路径 + **订单台账 GFM 表**（`studio.orders.table_md`） |

**「著书」的边界（最重要，零编造）**：产物是 `directives/work/<order_id>/` 下的
`00_著作计划.md`（订单要素回执 + 由「卷 / 篇结构」派生的章节规划表 + 验收口径）与
`01_卷首骨架.md`（三件套规划 + 封皮策略），**不是正文**。章节数由订单正则派生
（支持「五卷 · 20 章」中文数字），未指定就登记待规划、**不臆造章节**；规划汉字
明确标注「规划值非实测」。

- **不写 `books/`**：三书已封版；`wordcount.py` 只统计 `TARGETS` 三本，订单产物
  汉字计入 **0**，账本零漂移。正式正文著述须 CSA 授权（会动 `books/` 与合订本），
  届时 `--write` 重算账本、重生成合订本。
- **零发布动作**：commit / push / tag / PyPI / 站点全部归 CSA。

**分层与自检隔离**：`directives.py` 是**零 Qt 依赖的纯核心**（命名 / 原子写盘 /
解析 / 状态机 / 骨架 / 台账 md），Qt 层只做 watcher 与信号。`startWatching()` 由
真机 `main()` 显式调用，`--verify` **不启动**、自检改用
`StudioFacade(order_root=tempfile)` 做真实往返 → 真实 `directives/` 跑前跑后订单数
必须一致（**零污染**）。自检覆盖：同秒 `_2` 冲突、半截文件拒解析、`done` 态 + 2 份
产物、5 卷 20 章派生、幂等复跑不重复著书、watcher 挂载 + Qt 信号 300ms 到达 +
registry `done`。

**收尾改判 · 回库打磨坑位 49（11-29 19:22 → 收尾）**：首轮 `NovaDialog` 只做了
离屏冒烟（对象创建 / `popupCount=1` / 坏消息 0），**视觉专项截图却显示遮罩生效、
卡片整块空白** —— 根因是 `NovaDialogCard.qml` 的 `layer.effect: MultiEffect`
把整张卡片（含标题 / 正文 / 内容委托 / 按钮）一并纳入离屏纹理，Qt 6.12 下不渲染
（与 `NovaCard` 11-29 真机白色遮挡同源）。探针关闭 `card.layer.enabled` 后卡片
完整可见，坐实根因。按「不缘木求鱼，回库组件打磨」与 `NovaCard.qml` 既定范式，
回 `pyside-nova` 移除 `NovaDialogCard` / `NovaDialogShell` 两处的
`layer.effect: MultiEffect` 及未用的 `import QtQuick.Effects`，浮起层次改由
1px 描边色阶 `Qt.darker(NovaTheme.outline, 1.15)` 表达。**新增第七张正式截图**
`studio_order_dialog.png` 固化打开态，`verify_studio.py` 加静态红线锁（两库组件
源码不得再出现 `layer.effect: MultiEffect`）+ 运行时弹层 1 层 / 卡片可见断言。
生成器链已重跑（`NovaDialogShell.json` 仅 42 处机械行号派生、0 处非 line 变化）、
三 `--check` 全绿、147 类型零漂移 / 指纹 `9966483dda5a53c4`、qmllint 0 error
/ 571 warning 预算内。

**目录契约**见 `nova-book/directives/README.md`；`FACILITIES` 第 **9** 项「订书台」
对 `directives/` 做 `is_dir()` 实判（零臆造）。

**口径改判（史料不回改，另立条目）**：19:22 之前 ① 编书是「指令单只在内存呈现、
不落盘」；CSA 本轮授权改为「二次确认后落盘订书单」。自检的 `不落盘` 旧断言同步
改判为「`NovaDialog` 二次确认 / 未确认零落盘」，§5.1 与 `CHANGELOG` 另立条目。

## 4. 徽标与应用图标（qrc 资源系统）

**徽标「新星启卷」**：四芒新星（Nova）自翻开的书卷升起，青 → 靛紫渐变，
寓意以新星之光照亮书卷。应用位置：侧栏品牌区、顶栏、总览身份横幅、窗口 / 任务栏图标。

| 文件 | 角色 |
| --- | --- |
| `resources/icons/nova-studio.svg` | 完整徽标矢量源（唯一法源） |
| `resources/icons/nova-studio-mark.svg` | 简化星芒徽记矢量源（应用图标用） |
| `resources/icons/nova-studio.png` | 派生 PNG，QML 侧栏 / 横幅用 |
| `resources/icons/nova-studio-mark.png` | 派生 PNG，QML 顶栏小图用 |
| `resources/icons/nova-studio.ico` | 派生多尺寸 ICO，Windows 应用图标 |
| `resources/resources_rc.qrc` | Qt 资源清单，prefix `/nova_book/studio`（含 4 张主封皮） |
| `resources/images/cover20261127_01 / _28_01 / _29_01.png` | **UI 轮播** qrc 缩略副本（480×640），**禁手改**，由 `make_covers.py` 从 `images/` 全尺寸原图派生 |
| `studio/resources_rc.py` | `pyside6-rcc` 编译产物，**禁手改**，包内**唯一一份** |

引用形式：QML `qrc:/nova_book/studio/icons/...` 与
`qrc:/nova_book/studio/images/...`；Python `:/nova_book/studio/...`。

**`resources_rc.py` 确实用到了，而且就是「内存资源」**：它把 SVG / PNG / ICO 的字节
编进 Python 模块，`main.py` 顶层 `import resources_rc` 触发 `qInitResources()` 注册到
Qt 资源系统。运行时 `QIcon(":/...")`、QML `Image { source: "qrc:/..." }`、
自检 `QFile(":/...").readAll()` 全部从**进程内存的资源段**取字节，
**不再读磁盘 `resources/icons/`**；磁盘图标文件只在「改 SVG → 重派生 → 重编译」时使用。
自检新增「内存读取 8/8（5 图标 + 3 主封皮）+ 图标引用均为 `:/` / `qrc:/`、无磁盘路径」两项断言。

**封皮两层资产分工（CSA 16:15 确认 qrc / 16:46 一书一封皮 / 17:20 定调分工）**：
用途不同，**禁止混用**——

| 层 | 目录 | 分辨率 | 用途 |
| --- | --- | --- | --- |
| ① 书籍资产 | `<nova-book>/images/` | **1536×2048 未降采样** | `books/*/00-卷首/00_封面.md`、`articles/*_AllInOne.md`、出书 PDF / LaTeX |
| ② UI 轮播 | `src/nova_book/resources/images/` | 480×640 qrc 缩略 | NovaStudio 轮播（窗口约 116×150），运行时只读 `qrc:/` 内存 |

**CSA 17:20 拍板**：`00_封面.md` 必须用 `images/` 下未压缩、适合封皮尺寸的原图；
`make_covers.py` 派生的缩略副本只服务工作室轮播，**不得反向用于书籍卷首 / 合订本**。
book20261127_01 在 CSA 资产里无封皮原图，故由 `make_covers.py` 依 `BOOK_META`
程序化绘制一张 **1536×2048 全尺寸母版** `images/cover20261127_01.png`（本次新增资产，
非回改史料），再由母版派生 qrc 缩略图 —— 两份同源、零臆造、可复现。

**CSA 17:37 命名归一（「不要对应关系了」）〔史料；现行名见下方 11-30 段〕**：CSA 在 IDE 里直接改 `images/`，
使用中主封皮 = `cover001/002/003.png`（编号即书号），未使用备用 =
`cover0021/0031.png`（主名 + `1`，**零引用**）；`images/` 与
`resources/images/` **同名**，不再维护「中文原图名 ↔ 编号」映射。
4 张 CSA 原图仅改名（IDE rename / `git mv`），**字节零改动**；两个
`01_扉页.md` 的引用由 IDE 自动跟随改为 `cover002.png`（语义零变化）。

**🆕 11-30 03:xx 命名再归一（现行）**：CSA 下令四张主封皮按「著书日期 _ 当日序号」改名
（`cover001`→`cover20261127_01`、`cover002`→`cover20261128_01`、
`cover003`→`cover20261129_01`、`cover004`→`cover20261130_01`），两张备用同步归为
`cover20261128_02` / `cover20261129_02`。两层资产同名、字节零改动；文件名不再隐含书号，
`COVER_SOURCES` 两列显式映射为唯一法源。全链引用（卷首 / 合订本 / `cover.tex` / qrc /
`resources_rc.py` 重编译 / 生成器 / 自检门禁 / 文档）同步校准，`git mv` 保留历史。

`bridge.py::COVER_SOURCES` 仍是唯一法源，已由三列
`(qrc 缩略名, images/ 原图名或 None, 归属书号)` 简化为两列 `(文件名, 归属书号)`；
`COVER_ASSET_REL = "images"` / `COVER_GENERATED_FULL = "cover20261127_01.png"` /
`COVER_BACKUPS = ("cover20261128_02.png", "cover20261129_02.png")` 为资产锚点。
CSA 16:46 编号对齐书号，每张对应一部书籍：

| 书籍资产（`images/`） | 书号 | 书名 | 来源 |
| --- | --- | --- | --- |
| `cover20261127_01.png` | book20261127_01 | 预构范式与契约驱动开发 | **程序化绘制全尺寸母版**（1536×2048；CSA 资产无此书封皮，依 `BOOK_META` 生成） |
| `cover20261128_01.png` | book20261128_01 | 大国铝基 | CSA 原图（1536×2048） |
| `cover20261129_01.png` | book20261129_01 | 智慧工厂 | CSA 原图（1536×2048） |
| `cover20261128_02.png` / `cover20261129_02.png` | — | — | **备用**（未使用，零引用，留作后备） |

四书 `00_封面.md` 以 `../../../images/cover<YYYYMMDD>_<NN>.png` 引用对应全尺寸原图；
`articles/*_AllInOne.md` 由 `build_book.py` 规范化为 `images/cover<YYYYMMDD>_<NN>.png`。
`_build_covers()` 的 `src` 如实登记书籍资产原图、`origin` 区分
`generated` / `csa`，`asset` / `url` 登记 qrc 缩略图；轮播据此标注
「第 N/3 张 · 《书名》」。自检机检：卷首引用纯 ASCII 且不得含
`resources/images/`、三张书籍原图 `QImage` 实测 ≥1536×2048、
备用 2 张存在且零引用、`images/` 零中文名残留。

> **体积辨析（实测）**：4 张原图共 11.8MB（1536×2048），若编进 qrc
> 膨胀 **3.11×** → 约 **37MB**；480×640 缩略 3 张后产物约 **3.1MB**，
> 轮播窗口仅约 116×150，零画质损失。**书籍封面不走 qrc**，不受该约束；
> `images/` 原图由卷首 / 合订本 / 出书直接读盘，工作室运行时零磁盘读取。

重派生（改了 SVG / 封皮原图之后）：

```bash
python -m nova_book.studio.make_icons                      # SVG → PNG / ICO
python -m nova_book.studio.make_covers                     # 先绘 images/cover20261127_01.png 全尺寸母版，再派生 3 张 qrc 缩略
cd src/nova_book/resources && \
  pyside6-rcc resources_rc.qrc -o ../studio/resources_rc.py && \
  rm -f resources_rc_rc.py      # rcc 不带 -o 时的默认命名副产物，清理，包内只留一份
cd ../../.. && python -m nova_book.studio.main --verify     # 验证资源注册
```

`resources/resources_rc_rc.py` 是 rcc 默认命名副产物，与 `studio/resources_rc.py`
哈希曾完全一致（410,208 B 重复），已清理；`pyproject.toml` 的 `package-data`
因此只把一份 rc 打进发行包。

`main.py` 导入 `resources_rc`（模块级 `qInitResources()` 自动注册），
`app.setWindowIcon(QIcon(...))` + Windows `SetCurrentProcessExplicitAppUserModelID`
（`NovaPress.NovaStudio.1`）+ load 后 `root.setIcon(...)`——规避坑位 84
（任务栏图标按 exe + AppUserModelID 缓存）。QML 徽标用 `Image`，应用图标用 `QIcon`，
两者分层不互换（坑位 85 口径）。

## 5. 六个工作区

**指挥中心是主要工作，登堂入室、开门见山 → 导航首位且为默认首页**（11-29 拍板）。
`navItems` 顺序与 `StackLayout` children 顺序严格一致（`currentIndex` 直接映射
`navIndex`，错序会串页），自检断言 `win.navIndex == 0`、`navItems[0].id == "command"`。

| 序 | 区 | 内容 |
| --- | --- | --- |
| **0** | **指挥中心（默认首页）** | 垂直三行三工序：① 编书 ② 校书 ③ 出书，各行独立 md 报表（见 §5.1） |
| 1 | 总览 | 身份横幅（徽标）+ 指标四宫格 + 四书卡片 |
| 2 | 书架 | 书目表、卷次定位、口径声明 |
| 3 | 工具台 | 5 个真实只读门禁，点击运行、stdout 转 Markdown |
| 4 | 账本 | `wordcount.json` 事实表、字段契约、红线 |
| 5 | 关于 | 著者 / CSA 边界、CARF 六维、主题与徽标说明 |

**数据零编造**：全部来自 `reports/wordcount.json`；工具按钮对应磁盘真实脚本。
**零越权**：只跑 `--check` / `--target` / `--all` 等只读门禁，
commit / push / tag / PyPI / 站点一律不提供入口（归 CSA）。

### 5.1 编书指挥中心（默认首页 · 垂直三行三工序）

**CSA 11-29 14:32 拍板：还是按垂直三行布局。** 上一轮小诺评估三种分割后曾采纳
「上二下一」（C 方案），此处**如实记录被 CSA 改判、史料不回改**：

- 原评估（保留作史实）：A 水平三栏报表被压成 1/3 窄条；B 垂直三行「宽」换「矮」需三处
  滚动；C 上二下一让报表独占整行宽度、长命令不折行。**小诺据此选了 C**。
- **CSA 改判理由（语义优先于纯视觉）**：三行不该按「表单 / 设施 / 报表」这类 UI 部件切，
  而应按**出版工序**切 —— 编书 → 校书（巡书）→ 出书，每道工序各自**就近出 Markdown
  结果**，动线最短、开门见山。故回到垂直三行，并把报表下沉到各行。

三行语义（第 2 行名称由小诺拟定 **「校书 · 巡架稽核」**，取"校雠 / 巡架"之意：
查书、巡书、稽核质量与进度）：

| 行 | 工序 | 左侧操作 | 右侧结果（各自独立 `NovaMarkdown`） |
| --- | --- | --- | --- |
| **① 编书** | 下达指令 | 5 字段 `NovaField + NovaInput` 表单（`NovaRow/NovaCol` **12 栅格**，`stackLabel` 恒浮起）+ 下达 / 重置 / **封皮首创勾选框（默认勾选）** → **`NovaDialog` 二次确认** | `draftMd`：指令单预览 → 确认后订书单回执 + 订单台账（见 §3 末） |
| **② 校书** | 巡架稽核 | 三书进度（**书名在上、三信息在下并收窄**）+ **一书一封皮轮播 4 张（左右按钮 + 页码/书名）** + `md_checker --all` 巡检 | `auditMd`：编书进度情况 / 巡检结果 |
| **③ 出书** | 合订成书 | 选书 + 预演 / 二次确认 + 边界说明 | `publishMd`：build_book 构建结果 |

三行各带独立报表与**右侧竖排状态条**，`loadResult` 按 `gateId` 分流
（`facility`→②、`buildbook`→③），**结果互不串页**（自检新增两条报表隔离断言）。

**CSA 11-29 15:04 逐处打磨（真机三处红框批注，如实登记、史料不回改）**：

- **状态条右边竖排、让出垂直空间**：「待下达 / 巡检·PASS / 待构建」原为三行卡片
  右上角的横躺 `NovaChip`，现改为**每行右边缘细长竖条**（宽 30、文字逐字竖排、
  顶部带 `NovaIcon` 工序图标），三条在右侧自然成一竖列。竖条在 root 层按
  `cmdCol + rowN` 坐标定位，**不进三行布局流、不占一行垂直高度**；据此把每行顶部
  26px 标题 RowLayout 整体删除，约 **100px 垂直空间全数还给表单 / 报表**。
  工序名由报表内既有的 Markdown 大标题承重（`# ① 编书` / `# ② 校书` / `# ③ 出书`），
  图标移入竖条，**信息零丢失**。状态条仍由 `setChip(...)` 统一切换，
  `filled / outlined` 恒互斥（沿用芯片互斥教训，亮色下不隐形）。
- **md 表格对齐**：`md_checker.py --all` 输出是「空格填充 + 竖线 + `-----` 横线」的
  伪表格，旧 `run_gate` 逐行转 `- 列表项`，管道符在比例字体下散列、完全不对齐。
  `bridge.py::_console_to_md` 现识别连续含 `|` 的行块（≥2 行、列数一致、≥2 列）
  转成**规范 GFM 表格**（补 `| --- |` 分隔行、trim 各格、跳过横线行），并**表格优先**
  把进度日志置后，让矮行报表首屏就能看到表头 + 数据行；`NovaMarkdown` 的
  `tableGrid` 因此渲染出带边框、按列对齐的真网格。同时回库组件打磨
  `cellBody`（`anchors.top` → 铺满上下 + `Text.AlignVCenter`），单元格文字垂直居中。
- **输入框「垂直居中，字大些」**：红字批注指向书名框里用户输入的文字贴在框顶。
  根因是 `NovaInput.qml` 的 `TextInput` 只有 `anchors.fill`、未设 `verticalAlignment`
  （默认贴顶），字号仅 14px。回库组件补 `TextInput.AlignVCenter`、字号 `14→15`
  （dense `12→13`），`NovaField` 占位 label / prefix / suffix 同步、浮动 label `11→12`。
  纯内部实现，不新增公共成员，重跑生成器链后 **147 类型零漂移**。

**CSA 11-29 16:12 / 16:15 逐处打磨（真机红框批注 + 追加确认）**：

- **「封皮首创」勾选框**：真机批注在 ① 行按钮行下方画了勾选框 + 红字
  「封皮首创」，要求并入「下达编书指令 / 重置」同一行。用库组件
  `NovaCheckbox`（`modelValue` 绑定 `root.coverFirst`，`onValueChanged` 写回，
  `resetForm()` 一并复位）。勾选后指令单新增**封皮要素**（「首创封皮」/
  「沿用既有封皮」），并联动封皮轮播导航点着色。
- **三书信息移到书名下方并收窄**：② 行原为「书名 + 字数 + 进度条 + 达标」
  横排一行，红框圈住第一本、箭头指向书名列表。改为每本两行 —— 书名在上，
  下排「字数 + 固定 64px 进度条 + 达标 chip」紧凑左对齐（尾部 spacer 顶住、
  **不横铺整列**），三书列整体收窄，腾出横向空间。
- **封皮图片轮播（qrc 内存资源）**：腾出的空间放 `NovaCarousel` + 4 张
  `NovaCarouselSlide`，`autoplay: 4000` / `infinite` / `navigation` / 可滑动；
  窄高竖版容器（约 104×150）让 1536×2048 竖版封面 `PreserveAspectCrop` 裁切最小。
  CSA 16:15 追加确认「images 子目录放 resources/ 下就可以用 qrc」→ 因原目录是
  CSA 禁区（见 §4），改为 `make_covers.py` 派生缩略图进 `resources/images/`，
  运行时只读 `qrc:/`，**零磁盘读取、原图零回改**。

**CSA 11-29 16:46 五处（真机截图批注，如实登记、史料不回改）**：

- **① 封皮首创默认勾选**：`property bool coverFirst: true`，`resetForm()`
  复位回 `true`（不复位成 false）—— 默认即为每部书创建主封皮；指令单
  封皮要素改「首创封皮（默认勾选 · 为本书创建主封皮）」。
- **② 一书一封皮**〔史料命名；现行见 11-30 段〕：4 张图收束为 3 张主封皮 `cover001/002/003`，编号对齐
  `book20261127_01/002/003`，`_build_covers()` 增加 `bookId / bookTitle / bookIndex`；
  `book20261127_01` 在 CSA 资产里无封皮 → `make_covers.py` 依 `BOOK_META` 程序化绘制
  （深色科技底 / 银灰金属书名 / 节点网络光带），零臆造、可复现。
- **③ 轮播真正实现（根因修复）**：`NovaCarousel` 受控（坑位 22）只
  `emit updateModelValue`、不自写 `modelValue`，宿主缺写回 → `currentIndex`
  恒 0、`strip` 永不平移，表现即「轮播没有实现轮播」。补
  `onUpdateModelValue` 写回 + 上方《书名》标注 + 底部叠加控制条
  （显式 `‹` / `›` NovaBtn + 页码 `N/3`），**不占封面高度**。
  **真机截图二次打磨**：`arrows: true` 的库组件 34px 实心圆钮会遮住封面主体、
  且与底部按钮重复（默认勾选时 `warning` 橙色尤其突兀）→ 关掉 `arrows`，
  只保留底部一组左右按钮；书名改由上方独立标签承载，避免被按钮挤压截断。
  自检新增运行时实证：`next()` 后 `currentIndex` 必须变化。
- **④ 三书卷首三件套**：`book20261127_01/00_卷首/` 新建 `00_封面.md`（引用
  `cover001`）/ `01_扉页.md` / `02_版权页.md`（空文件，与另两书既有约定一致）；
  三书 `00_封面.md` 统一引用对应主封皮。卷首 md 计入汉字账本 →
  `wordcount.py --write` 重算 + 重生成三书合订本 + `--check` 校准：
  `53,922 / 825,396 / 100,092`，`gap=0`、`merged==source` 零漂移。
  **book20261127_01 沿用史料目录名 `00_卷首`（下划线）**，未改名以免动 22 处引用；
  如需统一为 `00-卷首` 请 CSA 拍板（独立议题）。
- **⑤ 标语换新 + 更凸显组件**：`motto` 改「**小诺出马 翰墨生花**」，底栏由
  灰色小字升级为 `NovaChip` 品牌印鉴（`filled` + 品牌色 + `◆` 印记），总览页
  身份横幅改「翰墨印鉴」块（半透明白底 + 加粗大字 + 字距），关于页
  `> **motto**` 由 manifest 数据驱动自动同步。

**行高按内容显式分配（1.5 : 1 : 1）**：`ColumnLayout` 用 `cmdCol.unit` /
`rowH` / `rowS` 显式给 `Layout.preferredHeight`，三行之和 + 2 处 spacing 正好等于页面高，
彻底绕开「定位器 / `RowLayout` 的 `implicitHeight` 恒为 0，按隐式高度比例分配时报表吃掉
全部高度、其余行塌成 0」的坑（上一轮实测复现过）。① 编书表单有三行浮动 label 输入框
+ 按钮，机械等分 228px 会裁掉「要求描述」与按钮（真机截图实测），故按 1.5 权重
给到 **294px**；②③ 内容少则 **196px**。三行仍整行等宽（1092px）、y 严格递增；
15:04 删除顶部标题行后，每行内容区又多出 26px + `spacingS`。

**好用层收紧**：逐项 `hint` 各占约 16px，3 行累计把按钮挤出 ① 行 → 去掉 hint，
示例信息并入右侧初始指令单说明；「要求描述」保留多行 `textarea` 但关掉 `autogrow`。
自检机检「5 个 `NovaInput` 零 `hint` / 零 `dense` / 零 `shadowText`」防回归。

三块能力，全部在工作室自己的窗口里完成：

1. **① 编书 / 下达编书指令**：书名（必填）、目标字数（汉字）、著者（默认
   `小诺（Nova）`，唯一署名）、卷 / 篇结构、要求描述 + **封皮首创勾选框**。
   点击生成 Markdown 指令单（要素 / 二次确认 / 流水线 / 边界），弹 `NovaDialog`
   以 `NovaMarkdown` 预览。**只有点「确定并下单」才落盘**订书单到 `directives/`；
   取消 / ESC / 点遮罩**零落盘**。确认后由小诺监视、登记、著书骨架，回执与订单
   台账回本行右侧。订单产物不写 `books/`、不改三书账本、不发布。
2. **② 校书 / 巡架稽核**：左侧三书进度（书名 + 下方三信息，收窄）+
   **一书一封皮轮播 3 张（qrc 内存资源 + 左右按钮 + 页码 / 书名）** + `bridge.py::FACILITIES`
   8 项逐项 `is_file()` / `is_dir()` 实判，零臆造；初始报表就是**编书进度情况**
   （三书汉字 / 目标 / 达成 / 合订本 / 达标的 GFM 表 + 账本合计）。
   「设施巡检」跑 `md_checker.py --all`（CSA 口头的 `md_check.py`，磁盘实名
   `md_checker.py`），结果**就地替换本行报表**。
3. **③ 出书 / 合订成书**：选 `book20261127_01/002/003` → 「合订本构建 · 预演」→
   **二次确认**「确认执行（写生成物）」→ 后台线程跑
   `build_book.py --book <id> --fast --no-docx`，stdout 转 Markdown 在**本行右侧**呈现。
   只写本地合订本生成物，不触 PDF / DOCX，零发布动作；二次确认避免误触写盘。

门禁走 `StudioFacade.runGate(gateId, arg)` 双 Slot 重载，结果经
`QMetaObject.invokeMethod` 排回主线程再 emit。自检已覆盖：三行初始报表、指令单生成、
二次确认预演态、`facility` 门禁 UI 全链路、三行报表隔离（**不实跑 buildbook 写盘**）。

## 6. 门禁

```bash
python -m nova_book.studio.main --verify     # 数据注入 13 项（含 covers 3 张 / orders 快照）/ 逐页 6/6 /
                                             # qrc 8 项 + 内存读取 8/8 + 引用静态断言 /
                                             # NovaIcon 法源 12 键 + 标题栏同步槽 /
                                             # 主题按钮右上角（唯一 + 可切换）/
                                             # NovaCardSection 10 处 / 手写包装 0 /
                                             # 输入框 5 个 standout+rounded（零 hint）/
                                             # 芯片互斥 / Dogfooding 品质阶梯口径五要素 /
                                             # 垂直三行布局（y 递增 / 等宽 / 各行 >150 /
                                             #   三报表齐备）/
                                             # 右侧三竖条（对齐 / 竖长比 / y 递增 / 互斥）/
                                             # 26px 标题行已删 / 伪表格→规范 GFM 表格优先 /
                                             # NovaMarkdown 单元格 + NovaInput 文字垂直居中 /
                                             # 封皮首创默认勾选 / 三书收窄 / 一书一封皮轮播
                                             #   （covers 3 张 qrc 可读 · count=3 · autoRunning ·
                                             #    左右按钮/页码 + 书名标注 · 受控写回后 currentIndex 真变化）/
                                             # 三书卷首三件套 + 封面引用 cover<日期>_<序号>.png 全尺寸原图 /
                                             #   （QImage 实测 ≥1536×2048 · 纯 ASCII · 备用 2 张零引用）/
                                             # 标语换新 + 印鉴组件 /
                                             # 左侧导航抽屉（三对象 + 折叠按钮 + Behavior /
                                             #   220→48→220px 运行时 + 两态互斥 + 收起态可切页）/
                                             # 表单 12 栅格（NovaRow 3 / NovaCol 5 /
                                             #   stackLabel 5 / 原生 GridLayout 0）/
                                             # 订书单流水线（NovaDialog 二次确认 / placeOrder /
                                             #   onOrderFinished / QFileSystemWatcher /
                                             #   纯核心往返：同秒 _2 / 半截拒解析 / done 态 /
                                             #   2 份产物 / 5卷20章 / 幂等 / Qt 信号 /
                                             #   真实 directives/ 零污染）/
                                             # 指挥中心三行初始报表 / 指令单预览（含封皮要素）/
                                             # 对话框打开态（弹层 1 层 / 卡片可见 /
                                             #   坑位 49 红线锁 · 两组件零 MultiEffect）/
                                             # 二次确认 / ① ② 报表隔离 / 门禁 UI 全链路 /
                                             # Qt 坏消息 0
python -m nova_book.studio.main --dump-data  # 数据快照（含 covers / facilities / orders / 品质信条）
qmllint -I <pyside-nova>/src/pyside_nova/qml  qml/*.qml   # 零 Error（顶栏直接用库组件 NovaBanner）
```

**§27〔史料 · 12-01 09:45，现行口径见下方 §28，本段逐字不回改〕著作寄语落位**：`verify_studio.py` 静态校验 `NovaBabber.qml` 存在且以库组件
`NovaBanner` 为骨架、`Main.qml` 有 `epigramBabber` 实例且经 `studio.manifest.epigram` / `motto`
注入（QML 与组件零硬编码）、`bridge.py::press_manifest()` 的 `epigram` 与 `docs/PUBLISH.md`
「九、双寄语」同源；真机 `findChild(QObject, "epigramBabber")` 读回两句。**工作室徽标语
`motto` = 「小诺出马 翰墨生花」不替换**，底栏 `mottoChip` / 总览 `mottoSeal` 零改动。

**§28（12-01 现行 · CSA「红框的内容去掉 / 小诺出马 工作室徽标 翰墨生花」）**：顶栏红框由
09:45 的本地 `NovaBabber` 两行横幅改为**直接用库组件 `NovaBanner` 三槽横排** —— `avatar` 槽
= 徽标语前半「小诺出马」、`content` 槽 = 工作室徽标图（`StudioTheme.logo`，qrc 承载、坑位 85）、
`action` 槽 = 徽标语后半「翰墨生花」；文字由 `studio.manifest.motto` 按空格 `split(" ")` 注入，
**QML 零硬编码**、唯一事实源不变。原 content 两行文字（整句 motto +「工作室徽标 · Nova Studio」）
整体退场；本地 `NovaBabber.qml` **删除**（退场不留残影），`epigramBabber` 实例退出；著作寄语
`epigram` 仍作品牌事实源守恒（`docs/PUBLISH.md`「九、双寄语」/ `bridge.py::press_manifest()`），
不删不改；底栏 `mottoChip` / 总览 `mottoSeal` 零改动。`verify_studio.py §27` 按新契约真实重写：
静态反向断言 `NovaBabber.qml` 不存在 + 三槽齐备 + QML 零硬编码，真机
`findChild(QObject, "studioMottoBanner")` 读回三段文字与徽标图、确认旧对象零残影。

自检产出**七张** 1360×860 截图：`studio_dark.png`（默认暗色 · 垂直三行首页）、
`studio_light.png`（亮色对照）、`studio_toolbench.png`（暗色工具台 + 真实门禁结果）、
`studio_command.png`（指挥中心 · 三行三报表 + 右侧竖排状态条 + 真 GFM 表格
+ 封皮首创勾选框 + 封皮轮播）、
`studio_command_light.png`（亮色指挥中心 · 对照输入框描边 / 竖条实心底 / 表格网格
/ 封皮图片与勾选框）、
`studio_sidebar_collapsed.png`（侧栏收起态 · 48px 图标窄条 + 顶栏分栏按钮 +
5 框等高 label 全浮起）、
`studio_order_dialog.png`（编书指令单 · **`NovaDialog` 二次确认打开态**：标题 /
说明 / `NovaMarkdown` 指令单正文 / 「返回修改 · 确定并下单」双按钮 / 遮罩压暗 /
描边色阶 —— 坑位 49 修复后的可视回归证据）。

## 7. 已知挂起项与待复验

- **工具台标题区重叠（真机红框）**：按 CSA 11-29 决定**挂起**，本次未触碰，
  保持原样。如需解冻，请 CSA 明示。
- **总览统计卡片真机白色遮挡**：11-29 13:19 用户再次反馈「依然有重叠」。
  本次按「不缘木求鱼」回到 pyside-nova 打磨了 `NovaCard`（移除 Qt 6.12 不可用的
  `MultiEffect` 阴影层，见 §3），**离屏截图四个卡片完整无遮挡、Qt 坏消息 0**，
  但离屏渲染路径无法复现真机现象，需**重启工作室真机复验**。
  若复验仍存在，再按真机渲染路径（DPI / 圆角裁剪 / GPU 纹理）另立专项，
  不在应用层继续加补丁。
- **`PUBLISHER.md` 书目表旧口径**（book20261128_01 `825,404`、book20261129_01「著述中」）
  与账本 `825,412` / `100,108` 已封版不符；章程第八条状态变更须 CSA 拍板，未动。


## 🆕 11-30 04:xx T40 · 书号日期制归一 + 四封皮轮播（现行；上方 03:xx 段及更早为史料）

- **书号**：`books/book001~004` → `book20261127_01` / `book20261128_01` / `book20261129_01` /
  `book20261130_01`，与封皮 `cover<YYYYMMDD>_<NN>` **同名对应**（CSA 拍板 8 位 YYYYMMDD）；
  日期制取代 3 位流水号（上限 999 本），按日分组、当日可 `_01`~`_99`，命名空间无限。
- **四封皮**：`resources/images/` 补 `cover20261130_01.png`（480×640，84,677 B），`resources_rc.qrc`
  4 条 alias + `pyside6-rcc` 重编译；轮播由 3 张扩到 **4 张**（第 4 个 `NovaCarouselSlide`），
  书卡由 3 本扩到 4 本；`COVER_PROGRAMMATIC` 如实登记 2 张非 CSA 资产的程序化封皮。
- **法源**：`bridge.py::COVER_SOURCES` 两列仍显式登记（防臆造），但两列同名可互推；旧「编号即书号」
  以日期制重建，T39「文件名不隐含书号」口径由 T40 覆盖。`verify_studio.py` 的 `checks` 改由
  `reports/wordcount.json` 现读（书数 / 总字数 / 达标数 / 封皮数禁硬编码），`--verify` EXIT=0：
  `books.length=4` / `totalHan=1,045,367` / `qrc 4/4 可读` / `count=4 真轮播` / 四书卷首 1536×2048 实测。
- **史料不回改**：11-28/29 日志、拆分前归档、CHANGELOG 与两个 PROMPT 的历史段、第19章一手日志
  选编及合订本对应段、`dist/*.whl` / `*.egg-info/SOURCES.txt` / `__pycache__`；订书单「三书账本」
  为 11-29 时点约定、书稿「三值/三列」为技术术语，均保留原样。**零发布、四仓 HEAD 未动**。


## 🆕 11-30 T50-A · 编书指挥中心三标签页 + 五条 NovaSplitter 分栏（现行；上方 §1~§7 与 04:xx T40 段为史料，逐字不回改）

- **令与方案**：CSA「把咱们的工作室美化一下，建议将这三部分隔离为三个 NovaTab，或是更好的实现，
  任务交给你了」+ 追加「1、3 tab 垂直分屏，加垂直 NovaSplitter；2 tab 如下调整：1、2 放在左侧
  加垂直分割，左侧跟轮播水平分割，加水平分割」（经确认 Tab2 取「三层嵌套」）。选「更好的实现」：
  不再垂直三行堆叠，改用库组件隔离三道工序。**史料不回改**：上方 §1~§7 中「垂直三行 / 三行 y 递增
  / 右侧三竖条（对齐 / 竖长比 / y 递增 / 互斥）/ 26px 标题行 / 进度条固定 64px / 静态 10 处
  NovaCardSection / 七张截图 / 15:04 账实校准」等均为**当时时点史实**，一字不改；现行口径见本段。
- **三标签页（受控契约，坑位 22）**：`CommandPage.qml` 新增 `property string activeStep: "draft"`
  （`draft` / `audit` / `publish`）+ 五条百分比尺寸属性 `draftSplitPct` / `auditSplitPct` /
  `auditInnerPct` / `auditLeftPct` / `publishSplitPct`。`NovaTabs`（`objectName: commandStepTabs`）
  内含 3 个 `NovaTab`，`NovaTabPanels`（`objectName: commandStepPanels`、`animated: false`）内含
  3 个 `NovaTabPanel`（`objectName: commandPanelDraft/Audit/Publish`）；组件只 emit `updateModelValue`、
  宿主写回 `root.activeStep`。**三份报表完全独立**：`draftMd` / `auditMd` / `publishMd` 与
  `loadResult(gateId, md, ok)` 分流链零改动，`Main.qml` 的 `Connections` 零改动；门禁 / 订书单信号链
  零改动；所有既有 `objectName` 全部保留。旧右边缘竖排状态条退场，改每面板头部横向 `NovaChip`
  状态胶囊（`filled` / `outlined` 恒互斥）；「本行右侧」文案统一改「本页右侧」。
- **五条 `NovaSplitter`（`unit: "percent"` · 受控写回）**：

  | # | objectName | 方向 | 左右 / 上下两槽 |
  |---|---|---|---|
  | 1 | `commandDraftSplit` | 竖直（`horizontal: true`） | ① 编书表单 + 工序速览卡 \| 指令单报表 |
  | 2 | `commandAuditSplitOuter` | 竖直 | ② 校书左侧区 \| 进度/巡检报表 |
  | 3 | `commandAuditSplitInner` | **水平**（`horizontal: false`） | 左侧区内：上方书列表+巡架稽核 \| 下方封皮轮播+封皮速览 |
  | 4 | `commandAuditSplitLeft` | 竖直 | 上区内：书列表 \| 巡架稽核 |
  | 5 | `commandPublishSplit` | 竖直 | ③ 出书选书+须知 \| 结果报表 |

  全部 `modelValue: root.*SplitPct` + `onUpdateModelValue` 写回、`separatorAriaLabel` / `a11yLabel` /
  `limits` 齐备；`before` / `after` 槽内 `Item` 均 `anchors.fill: parent`（避具名槽宽 0 坑，实测
  400 宽 / 46% → `before 184` / `after 210`）。出书选书由 5 个挤一行按钮改 `studio.books` 竖排
  `Repeater` 列表；新增「工序速览」/「一书一封皮·封皮速览」/「出书须知」三张卡填充留白；进度条
  `64 → 96`、书名字号放大、封皮轮播 `116 → 168`；③ 初始报表补五书合订本清单。
- **两处运行时机检真因（不缘木求鱼、不改库）**：① 非激活面板原用 `visible: false` → 隐藏面板几何
  塌成 0（实测 `commandAuditSplitInner w=0 h=0` / `commandCoverCarousel h=0` / `commandBookList w=0`），
  且右侧留约 20px 蓝色「[」形 `NovaIcon` shader 残影（内层 `clip` 与 `NovaTabPanels` 自身 `clip`
  都拦不住）→ 改 `opacity: root.activeStep === ...` 绑定（非激活不绘制但仍参与布局）+
  `animated: false` + 外层 `commandPanelsClip` 双保险，实测几何恢复 `577×549` / `577×340` /
  `168×181` / `369×340`、残影消除。② 订书单 Qt 门面间歇 `PermissionError` **非纯时序**：
  `QFileSystemWatcher` 同时监视订单与 `registry.json`，`os.replace` 与去抖重排并发写撞文件句柄 →
  在**纯核心** `directives.py` 根治：`_REGISTRY_LOCK` 进程内锁 + `pid/tid` 唯一临时名 +
  `_atomic_replace()` 对瞬时 `OSError` 做 6 次退避重试；状态机 `pending→registered→drafted→done` /
  幂等 / 零污染口径零改动（**非放宽判据**）。
- **`verify_studio.py` 真实校准（§22 / §23 / §24，旧判据标注史料不回改）**：三标签页隔离机检
  （静态 `1 Tabs / 3 Tab / 1 Panels / 3 Panel`、`modelValue: root.activeStep` ×2、
  `opacity: root.activeStep ===` ×3、零 `cmdCol.rowH` / `cmdCol.rowS`；运行时 `draft→audit→publish→draft`
  双索引同步 + 单页 `opacity=1`；`currentIndex` 显式 `None` 检查规避 `0 or -1`）；五条 Splitter 机检
  （`NovaSplitter {` ×5、`unit: "percent"` ×5、`before/after: Item {` 各 5、`horizontal: false` ×1、
  受控 `stepBy(16)` 写回后归位 46、`zip(..., strict=True)` 修 ruff B905）；状态胶囊机检（宽 > 高、
  `filled/outlined` 恒互斥、零 `_vertical` / 零 `split("").join` / 零 26px 标题行）；
  `registry done` 判定收紧为「精确匹配本次订单号 + 状态稳定轮询」、轮询上限 `5000 → 8000`、
  结果行公示三子项真值与信号明细。**新增两张工序切换截图** `studio_command_audit.png` /
  `studio_command_publish.png`（`qeval` 切 `activeStep` 后 `grabWindow()`），既有七张 + 本轮两张共
  **10 张**由 `--verify` 刷新。
- **门禁全绿**：`PYTHONPATH=src python -m nova_book.studio.main --verify` 连跑 **5 次全绿**
  （`PASS 工作室自检全绿` / Qt 坏消息 0 / `watched=True signal=True state=True`）·
  `pyside6-qmllint.exe CommandPage.qml` **EXIT=0** ·
  `ruff.exe check directives.py verify_studio.py` **All checks passed!** · 暗/亮色对比无白底白字。
  **零发布**（四仓 HEAD 未动、无 commit / push / tag / PyPI / 站点上线，发布全归 CSA）。
  明细见 `../../CHANGELOG.md` 现行段 + `.workbuddy/memory/2026-11-30.md` T50-A 段。

## 🆕 11-30 19:52 / 20:01 / 20:09 T50-D · ② 校书改「三列水平分割」+ 封皮速览卡退场（现行；上方 T50-A 段中五条 Splitter 方向与封皮速览表述为史料、不回改）

- **令**：CSA 截图红字标注 1 / 2 / 3 →「1、2 合并为上下放在左侧；3 放在中间，水平分割为三列」。
- **现行三列**：左列（① 书列表 + ② 巡架稽核 **上下堆叠**）｜中列（③ 封皮轮播 **独占铺满**）｜右列（校书进度报表）。
- **同批 20:01 退场**：CSA「红框部分去掉」→ 中间列「一书一封皮 · 封皮速览」卡（`commandCoverHint` / `coverHintCard`）**整块删除**、QML 内零残影；`commandCoverBox` 由固定 168px（`preferredWidth`/`min`/`max`）改 `Layout.fillWidth: true` 铺满中列，`separatorAriaLabel` 校准为「左列与封皮轮播分隔条」；`verify_studio.py` 原本无绑定该卡的断言，静态/运行时/受控判据**零放宽**。 **同批 20:09 追加**：CSA「去掉红框，让出宝贵的垂直空间」→ 封皮轮播顶部 `commandCoverTitle` 书名标注（16px + spacing 6）整块退场、中列封皮图上移独占全高；`verify_studio.py` 把该对象静态存在断言**反向校准**为「源码中不存在」（退场零残影的真实机检、非放宽判据），页码 / 左右按钮 / 受控写回 / `next()` 真轮播全保留；qmllint EXIT=0 · `--verify` EXIT=0（全绿 / 坏消息 0）· ruff 全净。
- **最小改动**：仅改 3 条 `NovaSplitter` 方向，**内容块零搬动**——`commandAuditSplitOuter` 保持竖直（左两列区 | 右列）、`commandAuditSplitInner` 由水平改**竖直**（左列 | 中列）、`commandAuditSplitLeft` 由竖直改**水平**（① 上 | ② 下）。仍 **5 条 / 4 竖直 + 1 水平**，唯一水平条由 L2 移到 L3。
- **受控尺寸重锚**：`auditSplitPct 54→64` · `auditInnerPct 62→45` · `auditLeftPct 64→58`；`separatorAriaLabel` / `a11yLabel` 同步校准，`limits` 下限沿用（首槽最小值语义自动适配）。
- **自检真实校准（非放宽）**：`verify_studio.py` 文档串新增 §25（§23 ② 的三层嵌套方向表述标注史料、不回改）；`expected_horizontal` 改 `(True, True, True, False, True)`，静态 `horizontal: false == 1`、5 条、受控 `stepBy(16)` 写回归位 46 全部不变；截图标题改「三列 NovaSplitter」，`studio_command_audit.png` 由 `--verify` 刷新为三列可视回归证据。
- **门禁**：`pyside6-qmllint.exe CommandPage.qml` **EXIT=0** · `PYTHONPATH=src python -m nova_book.studio.main --verify` **EXIT=0**（`PASS 工作室自检全绿` / Qt 坏消息 0 / 10 张截图刷新）· `ruff check verify_studio.py` **All checks passed!**。**零发布**（四仓 HEAD 未动）。

## 🆕 11-30 深夜 T52 · 第六部书《夜里生花》+ 全链 5→6 本同步（现行；上方 T50-A / T50-D 段中的三书 / 四张 / 五书 / 五张为史料、逐字不回改）

- **令**：CSA「处理好之后，就著书吧，小诺出马，翰墨生花🤝数量、书名不限」——书名 / 卷数 / 篇幅 / 数量全由著者自主厘定。
- **定题**：《夜里生花》（副题「守夜人手记——关于无人看见处的造物、克制与留灯」）· 书号 `book20261130_03` · **四卷十二章（一夜四更）** · 守夜人手记 / 夜话散文。素材只取真实现场纪律，不虚构对话、不把工程纪律包装成玄学。
- **产出**：12 章 + 卷首 6 篇 + 附录 6 篇 + README；数据法源 `tools/chapters/ch01~ch12.py`（每章八件套）+ 渲染器 `tools/build.py`（生成物禁手改、连跑两次零漂移）+ 首创书皮 `tools/make_cover.py`（夜 / 灯 / 花意象，固定坐标零随机零外部素材）；`images/cover20261130_03.png` 1536×2048 全尺寸母版；`articles/book20261130_03_AllInOne.md` 合订本。
- **实测**：分卷源 **42,455 汉字 / 24 篇** · 合订本 42,455 零漂移 · 目标 40,000 为保守下界；**六书合计 `1,166,571`**（旧五书 `1,124,116` 史料不回改 + `42,455`）。
- **全链 5→6（判据收紧、非放宽）**：`wordcount.py` 六书 TARGETS → `reports/wordcount.json --write` · `bridge.py`（COVER_SOURCES / BOOK_META / COVER_PROGRAMMATIC / `_build_books` / `run_gate` 白名单 / 六书文案）· `make_covers.py` 派生第 6 张 qrc 缩略（既有 5 张 sha256 **零漂移**）→ `resources_rc.qrc` 登记 → `pyside6-rcc` 重编译 `resources_rc.py` · `CommandPage.qml` **补第 6 个 `NovaCarouselSlide`** + 选书说明 / 合订本清单注释 5→6 + 边界「三书」→「正式书目」+ 头部「现 5 张」→「T52 现行 6 张」· `README_zh.md` 六书达标门禁 · `verify_studio.py` §26 + `_QRC_ASSETS` 3→6 张 + `count==6` + qrc 6/6 + 六书卷首 1536×2048 实测 + `NovaCarouselSlide {` ×6 静态锁。
- **首轮真实 FAIL 与修复（不圆场）**：补完数据层后 `--verify` 报 `count=5`——根因是 `NovaCarousel.count = _slides.length`，而 QML 只写了 5 个显式 `NovaCarouselSlide`。补第 6 张幻灯片后复跑 EXIT=0，**不改判据、不放宽门禁**，并把静态锁一并收紧防漏张。
- **门禁全实跑**：`--verify` **EXIT=0**（`PASS 工作室自检全绿` / Qt 坏消息 0 / 10 张截图 / books.length=6 / covers.length=6 / count=6）· `pyside6-qmllint` EXIT=0 · `wordcount --check` / `--target all` EXIT=0 · `build.py` 跑前跑后 25 个 md 零漂移 · `md_checker --all` EXIT=0（第六部空壳 **0**）· `build_anthology --check` EXIT=0 · 新增 14 个 py **ruff 全净**、`wordcount.py` 1 条 `UP009` 为存量（`git diff` 实证无 +/-）、按 CSA 拍板挂账不修、零新增。
- **史料不回改**：上方 §1~§7 与 T40 / T50-A / T50-D 段中的「三书 / 四张 / 五书 / 五张 / 4 张轮播」等为各时点真实快照；UI 组件数 `==5`、`NovaSplitter==5`、`NovaCol==5`、订书单「5 卷 20 章」等**非书数判据一概不动**。现行书目 **6 部**、主封皮 **6 张**、qrc 缩略 **6 张**。
- **零发布**：四仓 HEAD 未动、零 commit / push / tag / PyPI，本地工作树改动归 CSA 处置。明细见 `../../CHANGELOG.md` T52 段 + `.workbuddy/memory/2026-11-30.md` T52 段。
