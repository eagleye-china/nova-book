// src/nova_book/studio/qml/AboutPage.qml
// 关于：出版社身份、著者口径、CARF/六维、发布边界、工作室主题与徽标、工作树史实。
// qmllint disable unqualified
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Nova.Services
import Nova.Controls
import "."

Item {
    id: root
    clip: true

    readonly property string aboutMd: {
        const m = studio.manifest;
        const lines = [
            "# 关于 · 小诺（Nova）AI 出版社",
            "",
            "> **" + m.motto + "**",
            "",
            "| 项 | 事实 |",
            "| --- | --- |",
            "| 社名 | " + m.press + " |",
            "| 著书者 | " + m.author + "（唯一署名） |",
            "| 编委 / 发布 | " + m.editorial + " |",
            "| 方法论 | " + m.method + " |",
            "| 账本口径 | " + m.ledger + " |",
            "",
            "## Dogfooding · 用自己的组件",
            "",
            "**吃自己的狗粮（Dogfooding）**：自家应用优先使用自家 `pyside-nova` 库组件，",
            "在真实使用场景里验收、暴露问题、反哺打磨 —— 而不是只在演示里摆着看。",
            "工作室就是这条约定的第一个用户：",
            "",
            m.dogfooding,
            "",
            "## 组件品质阶梯 · 不封版（CSA 11-29 定调）",
            "",
            "> **每个组件都没有封版，常驻打磨期。** 品质要一路爬到 C 天花板：",
            "",
            "| 阶 | 读音 | 含义 | 检验 |",
            "| --- | --- | --- | --- |",
            "| ① 能用 | néng | 功能成立、契约可解析 | 静态门禁 / API 冻结面零漂移 |",
            "| ② 好用 | **hǎo**（三声） | 顺手、不别扭、布局不塌陷 | 真机截图 / 六维观感与友好度 |",
            "| ③ 好用 / 喜欢用 | **hào**（四声） | 愿意用、乐于用、有质感 | CSA 真机「真漂亮」验收 |",
            "",
            m.quality,
            "",
            "- **CARF → C 天花板**：构想(C) · 实现(A) · 打磨(R) · 封版(F) 里，组件**不进 F**，",
            "  打磨发现问题就回到 C 重新校准标准，一轮轮把 C（天花板）顶得更高 → 螺旋上升。",
            "- **与「封版」不矛盾**（账实校准，避免误读）：`v1.11.0` / `v0.6.0` 的 tag 与发布是",
            "  **发行节奏**（版本快照，归 CSA）；这里的「不封版」说的是**组件品质永不宣布完工**。",
            "  版本可发布，组件继续打磨 —— 近几轮回去打磨 `NovaCard` / `NovaCardSection` /",
            "  `NovaField` 就是这个信条的实证：实现层纯内部改动，147 类型公共面零漂移。",
            "  【现行 12-04 注记】上句 147 为当时时点冻结面；现行已重锚至 **1.18.0 / 175 类型 / 指纹 `86e9e6c9ec4a09c0`**（Quasar 2.36.0 对标 additive 补齐）。原句为沿革史实、逐字保留。",
            "",
            m.versionNote,
            "",
            "## 发布边界（铁律）",
            "",
            m.boundary,
            "",
            "## 工作室主题与徽标",
            "",
            "- **专属暗色**：工作室启动即暗色。`StudioTheme` 是唯一法源（深墨蓝表面层级 + 品牌青），",
            "  与 `NovaTheme`（库组件设计令牌）同步切换；**右上角主题按钮**可切亮色对照。",
            "  暗色时 Windows **系统标题栏**也由 DWM 同步置暗（坑位 86），亮色还原，",
            "  客户区与非客户区不再一深一浅。",
            "- **跨窗口约定**：以后每个窗口都有亮/暗切换按钮，并且**都放在右上角**；",
            "  与 `NovaIcon` 图标成对，侧栏只留指针文字，不设第二处入口。",
            "- **徽标「新星启卷」**：四芒新星（Nova）自翻开的书卷升起，青 → 靛紫渐变，",
            "  寓意以新星之光照亮书卷；应用于侧栏品牌区、顶栏、总览横幅与窗口图标。",
            "- **图标资源**：`resources/icons/` 存放矢量 SVG（唯一法源）与派生的 PNG / ICO，",
            "  经 `resources/resources_rc.qrc` 编译进 Qt 资源系统（`studio/resources_rc.py`，禁手改）。",
            "  运行时 `QIcon` / QML 只取 `:/` 与 `qrc:/` 路径，**读的是进程内存里的资源段，",
            "  不再读磁盘 SVG/PNG**；磁盘图标文件只在重派生/重编译时使用。",
            "  Windows 任务栏图标按 AppUserModelID 固定，避免 exe 缓存导致的图标错位（坑位 84）。",
            "",
            "## 为什么是工作室",
            "",
            "出版社的能力原本散落在 CLI 脚本里：字数账本、达标门禁、空壳扫描、合订本幂等、公式库自检。",
            "工作室把它们聚合为一个可视化操作台：**看得见的账本、点得动的门禁、零编造的呈现**。",
            "",
            "- 数据零编造：所有数字来自 `reports/wordcount.json`。",
            "- 门禁零越权：只运行只读 / 幂等命令，不碰发布链。",
            "- 库组件优先（**Dogfooding**）：NovaCard / **NovaCardSection** / NovaMarkdown /",
            "  NovaChip / NovaBtn / NovaScrollArea / NovaScreen / NovaTheme / **NovaIcon** /",
            "  **NovaField** / **NovaInput** / **NovaCheckbox** /",
            "  **NovaCarousel + NovaCarouselSlide**，零手搓基础控件。",
            "  卡片内容 10 处全部由 `NovaCardSection` 组织（三行卡 + 三报表卡 + 总览 / 工具台），",
            "  手写 `Item` 双层包装清零。",
            "  所有功能图标由库组件 `NovaIcon` 的 SVG path 通道渲染（12 键唯一法源），",
            "  离线零网络、零 CDN、零新增图标文件。",
            "- **不缘木求鱼**（回去打磨库组件）：真机统计卡片重叠经诊断判为 `NovaCard`",
            "  组件自身契约问题，已移除 Qt 6.12 不可用的 `MultiEffect` 阴影层；",
            "  输入框扁平隐形经诊断分两层 —— 组件层 `NovaField._border` 错用装饰线",
            "  `outline`（亮色约 1.2:1），改用控件边界 `outlineStrong`（AA 3:1）并补",
            "  浮动 label 缺口；`NovaCardSection` 补 `column.height` 跟随 root 以支持撑满。",
            "  三处均为纯内部实现、不新增公共成员，重跑生成器链后 API 冻结面",
            "  **147 类型零漂移 · 指纹 `9966483dda5a53c4` 不变**。",
            "  【现行 12-04 注记】当时指纹 `9966483dda5a53c4`；现行冻结面 **1.18.0 / 175 / `86e9e6c9ec4a09c0`**。上句为沿革史实、逐字保留。",
            "- **编书指挥中心**：主要工作，登堂入室、开门见山 → **导航首位且为默认首页**。",
            "  CSA 11-29 拍板回到 **垂直三行三工序**（推翻上一轮「上二下一」，如实登记）：",
            "  **① 编书**：下达编书指令（书名 / 字数 / 著者 / 结构 / 要求描述，只发意图零落盘）；",
            "  **② 校书**（巡架稽核，取「校雠/巡架」之意）：`md_checker.py --all` 巡检 +",
            "  各书**编书进度情况**（账本实况表），结果以 Markdown 呈现；",
            "  **③ 出书**：选书 + 二次确认后 `build_book.py` 合订成书，结果以 Markdown 呈现。",
            "  【现行 12-04 注记】出书现为**点按钮立即执行、只写本地生成物**（零发布动作），不再二次确认；上句记录 11-29 当时行为。编书指令单的 `NovaDialog` 二次确认下单仍保留。",
            "  三行各带一张独立 `NovaMarkdown` 报表，**结果就近显示**，互不污染；",
            "  每行「左操作面板 + 右报表」，行高显式分配（不依赖 implicitHeight）。",
            "  输入框统一 `standout + rounded`、去 dense、去冗余 shadowText。",
            "  **CSA 15:04 三处打磨**：① 三个状态标签从右上角横条改为右边缘",
            "  **细长竖排状态条**（文字逐字竖排 + 工序图标），删掉每行 26px 标题行",
            "  让出约 100px 垂直空间；② `md_checker` 伪表格转成规范 GFM 真表格、",
            "  回打磨 `NovaMarkdown` 单元格垂直居中，修「表格丑陋对不齐」；",
            "  ③ 回库组件打磨 `NovaInput`（文字垂直居中 + 字号 14→15）落实",
            "  红字批注「垂直居中，字大些」。三处均为纯内部实现 / 应用侧口径，",
            "  API 冻结面仍是 **147 类型零漂移 · 指纹 `9966483dda5a53c4`**。",
            "  【现行 12-04 注记】那时点冻结面为 147 / `9966483dda5a53c4`；现行 **1.18.0 / 175 / `86e9e6c9ec4a09c0`**。上句为沿革史实、逐字保留。",
            "  **CSA 16:12 / 16:15 三处打磨**：① 行按钮行并入「封皮首创」",
            "  `NovaCheckbox`（指令单新增封皮要素、`resetForm` 一并复位）；",
            "  ② 行三书改「书名在上、字数/进度条/达标在下」并收窄，",
            "  腾出横向空间加封皮轮播 `NovaCarousel`（现行全库 79 张、自动播放、可滑动）。",
            "  封皮图现行走 **项目根 `images/` 全尺寸原图**（1536×2048）以 `file:///` URL 直读，",
            "  `NovaCarousel` 的 PreserveAspectCrop 自动等比裁剪铺满；旧的 `resources/images/`",
            "  480×640 qrc 缩略层与 qrc 封面别名已物理删除，qrc 仅余 6 项固定图标 / 头像走内存资源。",
            "  卷首 / 合订本引用的 `images/` 原图与轮播同源、一份资产，**零回改**。",
            "- 单窗口切换：六个工作区共用一个 StackLayout，不叠窗、不留残影。",
            "",
            "## 工作树史实（近期）",
            ""
        ];
        for (var i = 0; i < studio.history.length; ++i) {
            lines.push("- **" + studio.history[i].tag + "** " + studio.history[i].text)
        }
        lines.push("")
        lines.push("## 运行")
        lines.push("")
        lines.push("```")
        lines.push("python -m nova_book.studio.main              # 启动工作室（src 布局）")
        lines.push("python -m nova_book.studio.main --verify     # 离屏自检 + 十张截图")
        lines.push("python -m nova_book.studio.main --dump-data  # 打印数据快照")
        lines.push("nova-studio                                  # 安装后的 console script")
        lines.push("```")
        return lines.join("\n")
    }

    NovaCard {
        id: card
        anchors.fill: parent
        anchors.margins: NovaTheme.spacingL
        flat: false
        elevated: true
        elevation: 2
        bordered: true

        Item {
            id: cardBody
            width: card.width
            height: card.height
            clip: true
            NovaMarkdown {
                anchors.fill: parent
                anchors.margins: -12
                markdown: root.aboutMd
                showToc: false
                outlined: false
                openLinksExternally: false
                a11yLabel: "出版社身份与边界"
            }
        }
    }
}
