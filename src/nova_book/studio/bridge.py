# studio/bridge.py
"""小诺工作室数据桥：把出版社的真实资产与门禁包装成 QML 可消费的上下文。

设计铁律（与 nova-book 账本一致）：
* 零编造：书籍/字数/达标状态全部来自 reports/wordcount.json（唯一事实源），
  工具清单来自磁盘上真实存在的 scripts/*.py，README/章程来自磁盘文件。
* 零越权：所有「运行门禁」只调用只读/幂等命令；commit/push/tag/PyPI/站点
  一律不提供按钮（T81：发布权移交小诺，经 nova-forge git / pypi 执行，GUI 不代发）。
* 零第三方依赖：仅 PySide6 + 标准库。

QML 侧通过 setContextProperty 注入的 studio（StudioBridge 实例）访问：
* studio.books   —— QVariantList<QVariantMap>，书目卡片数据
* studio.metrics —— QVariantMap，全局指标
* studio.tools   —— QVariantList<QVariantMap>，工具台清单
* studio.covers  —— QVariantList<QVariantMap>，封皮轮播（images/ 全尺寸原图 file URL）
* studio.toolDoc(gateId) —— 该门禁的说明 Markdown
* studio.runGate(gateId) —— 异步运行真实 CLI，结束发 gateFinished(gateId, md, ok)

══ 12-03 15:5x 现行（CSA「③ 出书选书区改 NovaTable + 每行三按钮」拍板 · 上方为史料）══
studio.books 每项新增 mergedExists（磁盘实判 articles/YYYY/MM/DD/<id>_AllInOne.md），
供 NovaTable 行内「合订本」按钮 disable（已存在→不可用）。COMMAND_GATES 在 buildbook
之外新增 buildpdf（--no-docx）/ builddocx（--no-pdf）两个出格式门禁：均走非 --fast
的「出格式路径」，合订本已存在则跳过合并直接复用，绝不重新生成合订本；两者带
require_anthology 前置校验，合订本缺失时直接拒绝、不触发 merge_markdown。
build_book.py 同步 additive --no-pdf（只出 DOCX），缺省行为零变更。
"""
from __future__ import annotations

import colorsys
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parent


def find_root() -> Path:
    """向上探测 nova-book 根（锚：pyproject.toml + reports/wordcount.json）。

    src 布局下本文件位于 src/nova_book/studio/，相对根需上溯 3 层；
    以磁盘事实为准，不用硬编码层数，避免再次迁移时静默错位。
    """
    for p in (STUDIO_DIR, *STUDIO_DIR.parents):
        if (p / "pyproject.toml").is_file() and (p / "reports" / "wordcount.json").is_file():
            return p
    return STUDIO_DIR.parents[2]  # src/nova_book/studio → nova-book


NOVABOOK_ROOT = find_root()
SCRIPTS_DIR = NOVABOOK_ROOT / "scripts"

# 封皮两层资产（CSA 11-29 17:20 定调 / 17:37 命名归一）——用途不同，禁止混用：
#   ① 书籍资产 = <nova-book>/images/ 全尺寸原图（1536×2048，未降采样），
#      供 books/*/00-卷首/00_封面.md、articles/*_AllInOne.md 与出书使用。
#   ② UI 轮播 = src/nova_book/resources/images/ 480×640 qrc 缩略副本，
#      仅供 NovaStudio 轮播（窗口约 116×150），运行时从进程内存读。
#
# 11-30 04:xx T40 命名再归一（现行）：书目录与封皮**同名对应**
#   book<YYYYMMDD>_<NN>  ↔  cover<YYYYMMDD>_<NN>
# 日期制取代 3 位流水号（原上限 999 本），按日分组、当日可 _01~_99，命名空间无限；
# 旧「编号即书号」以日期制重建，T39「文件名不隐含书号」口径作废。
# 唯一法源 COVER_SOURCES = (封皮文件名, 书号) 两列仍显式登记（防臆造、顺序即书号序），
# 但两列同名可互推；images/ 与 resources/images/ 两层资产同名，零臆造。
#   cover20261127_01.png 由 make_covers.py 依 BOOK_META 程序化绘制全尺寸母版
#   （CSA 资产无此书封皮），再由母版派生 qrc 缩略图，两份同源、零臆造。
# 备用图（未被任何封面引用）见 COVER_BACKUPS：命名 = 同日 _02，留在
# images/ 待用；4 张 CSA 原图仅改名（git mv / IDE rename），字节零改动。
# T81-⑥（12-02 06:2x）：书号/封皮一律由 books/catalog.json 单一事实源运行时派生，
# 消除 T80 新增 14 本时漏改的硬编码 7；后续著书（如《庄子》）只需登记 catalog，
# 门面 / 轮播 / qrc 全链自动适配。老 7 本用 cover<日期>_<序号>.png（CSA 资产），
# 新书用 cover<日期>_<序号>.png（书系工厂程序化封面），按磁盘实际命名零臆造。
#
# ══ 12-03 13:4x 现行（CSA「轮播改读项目根 images/」拍板 · 上方为史料，不回改）══
# 两层资产**合一**：书籍卷首 / 合订本 / UI 轮播统一读
#   <nova-book>/images/YYYY/MM/DD/<name>（1536×2048 全尺寸原图，77 张齐备）。
# covers[].url 由磁盘绝对路径派生 file:/// URL，QML Image 直读；
# NovaCarouselSlide 默认 fillMode=PreserveAspectCrop 自动等比裁剪铺满（零改库组件）。
# src/nova_book/resources/images/ 71 张 480×640 缩略 + qrc 22 条封面别名物理删除；
# nova-avatar.svg 迁 resources/icons/ 保账户头像零回归，qrc images 前缀归零；
# resources_rc.py 重编译后仅 6 项固定资源（5 图标 + 1 头像）。
def _load_catalog() -> list[dict]:
    p = NOVABOOK_ROOT / "books" / "catalog.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    return data["books"]


CATALOG = _load_catalog()
CATALOG_IDS = [x["id"] for x in CATALOG]
# 封面命名全库唯一：book<YYYYMMDD>_<NN> ↔ cover<YYYYMMDD>_<NN>.png（磁盘即事实源）。
# 仅这两部用 CSA 原图缩略，其余（含全部新书）为程序化封面。
CSA_COVER_IDS = {"book20261128_01", "book20261129_01"}


def _cover_name(book_id: str) -> str:
    date_nn = book_id.removeprefix("book")
    return "cover" + date_nn + ".png"


COVER_SOURCES = [(_cover_name(bid), bid) for bid in CATALOG_IDS]

# 书籍资产目录（相对 NOVABOOK_ROOT）；卷首 00_封面.md 用 ../../../images/<name> 引用。
COVER_ASSET_REL = "images"
# 12-03 现行：轮播直读同一份全尺寸原图（两层合一）。file:/// 前缀由磁盘绝对路径
# 派生，QML Image 直接加载；resources/images/ 缩略层与 qrc 前缀已退场。
COVER_ASSET_ROOT = NOVABOOK_ROOT / COVER_ASSET_REL
COVER_FILE_URL_PREFIX = COVER_ASSET_ROOT.as_uri() + "/"


def cover_image_rel(name: str) -> str:
    """封面资产按书号内嵌日期归档：``YYYY/MM/DD/<name>``（qrc URL 不变）。"""
    d = name[5:13]
    if len(d) != 8 or not d.isdigit():
        raise ValueError(f"无法推导封面归档日期：{name}")
    return f"{d[:4]}/{d[4:6]}/{d[6:8]}/{name}"


# 12-03 15:5x 现行：合订本磁盘实判（出书页 NovaTable 行内按钮 disable 依据）。
# 与 scripts/book_paths.py::article_path 同口径（唯一路径法源），此处内联同规则
# 以免 studio 运行时污染 sys.path；一律以 is_file() 实判，零编造。
ARTICLE_ASSET_REL = "articles"
ARTICLE_ASSET_ROOT = NOVABOOK_ROOT / ARTICLE_ASSET_REL


def anthology_rel(book_id: str) -> str:
    """合订本按书号内嵌日期归档：``YYYY/MM/DD/<book_id>_AllInOne.md``。"""
    d = book_id.removeprefix("book")[:8]
    if len(d) != 8 or not d.isdigit():
        raise ValueError(f"无法推导合订本归档日期：{book_id}")
    return f"{d[:4]}/{d[4:6]}/{d[6:8]}/{book_id}_AllInOne.md"


# 程序化生成的全尺寸母版名（落 COVER_ASSET_REL 下，1536×2048 未降采样；
# make_covers.py 仅对此一项重绘，其余一律从 images/ 原图缩略）
COVER_GENERATED_FULL = "cover20261127_01.png"
# 非 CSA 资产（程序化生成）的封皮：供 covers() 的 origin 如实登记，零臆造。
# 与上面单值不同——cover20261130_01 由 book20261130_01/tools/make_cover.py 首创，不需本脚本重绘。
COVER_PROGRAMMATIC = tuple(
    name for name, bid in COVER_SOURCES if bid not in CSA_COVER_IDS
)
# 备用封皮（未使用，命名 = 同日 _02），零引用、留作后备
COVER_BACKUPS = ("cover20261128_02.png", "cover20261129_02.png")

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

# 书名：来自各书卷首的磁盘事实，不臆造。
# 老 7 本保留 CSA 时代精确元数据（卷篇/副题/主色逐字守恒）；
# 新书一律从 catalog.json 的 title_zh / subject_zh 派生，卷篇取书系工厂
# 恒定「六卷 · 12 章」，主色由书号 SHA-256 确定性派生（零臆造、可复现）。


def _accent(book_id: str) -> str:
    hue = hashlib.sha256(book_id.encode()).digest()[0] * 360 // 256
    r, g, b = colorsys.hls_to_rgb(hue / 360, 0.58, 0.55)
    return f"#{round(r * 255):02X}{round(g * 255):02X}{round(b * 255):02X}"


_BOOK_META_LEGACY = {
    "book20261127_01": {
        "title": "预构范式与契约驱动开发",
        "subtitle": "从失控的前端到预判与契约的造物之道",
        "volumes": "五卷 · 19 篇",
        "accent": "#5B6EF5",
    },
    "book20261128_01": {
        "title": "大国铝基",
        "subtitle": "600kA 铝电解认知革命与工业超脑实践",
        "volumes": "五卷 · 20 章",
        "accent": "#26A69A",
    },
    "book20261129_01": {
        "title": "智慧工厂",
        "subtitle": "从自动化孤岛到自主运行",
        "volumes": "五篇 · 20 章",
        "accent": "#F59E0B",
    },
    "book20261130_01": {
        "title": "飞天10秒",
        "subtitle": "感慰前人 · 激励后人 · 催人奋进",
        "volumes": "五卷 · 20 章",
        "accent": "#E5484D",
    },
    "book20261130_02": {
        "title": "共生之道",
        "subtitle": "当人类伙伴遇上超脑",
        "volumes": "五卷 · 20 章",
        "accent": "#3FB8AF",
    },
    "book20261130_03": {
        "title": "夜里生花",
        "subtitle": "守夜人手记——关于无人看见处的造物、克制与留灯",
        "volumes": "四卷 · 12 章",
        "accent": "#D9A441",
    },
    "book20261201_01": {
        "title": "PySide-Nova——QML 世界的新星",
        "subtitle": "PySide-Nova，QML 世界的 Quasar。",
        "volumes": "六卷 · 12 章",
        "accent": "#4FC3F7",
    },
}
BOOK_META = dict(_BOOK_META_LEGACY)
for _row in CATALOG:
    _bid = _row["id"]
    if _bid in BOOK_META:
        continue
    BOOK_META[_bid] = {
        "title": _row["title_zh"],
        "subtitle": _row["subject_zh"],
        "volumes": "六卷 · 12 章",
        "accent": _accent(_bid),
    }

# 工具台清单：只登记磁盘上真实存在的脚本，命令只读/幂等，零发布动作。
TOOLS = [
    {
        "id": "wordcheck",
        "name": "字数账实机检",
        "icon": "count",
        "desc": "全库书目汉字数实测 + 账本一致性（--check），唯一事实源，零虚报。",
        "cmd": "wordcount.py --check",
    },
    {
        "id": "target",
        "name": "达标门禁",
        "icon": "target",
        "desc": "全库书目目标字数硬门禁（--target all），未达标 exit 1。",
        "cmd": "wordcount.py --target all",
    },
    {
        "id": "mdscan",
        "name": "空壳扫描",
        "icon": "scan",
        "desc": "全库 Markdown 质量扫描（md_checker.py --all），空壳数如实显示。",
        "cmd": "md_checker.py --all",
    },
    {
        "id": "anthology",
        "name": "合订本幂等",
        "icon": "book",
        "desc": "合订本生成幂等校验（build_anthology.py --check）。",
        "cmd": "build_anthology.py --check",
    },
    {
        "id": "formula",
        "name": "公式库自检",
        "icon": "formula",
        "desc": "《智慧工厂》随书公式库实跑自检（smart_factory_formulas.py）。",
        "cmd": "smart_factory_formulas.py",
    },
]

TOOL_DOCS = {
    "wordcheck": (
        "## 字数账实机检\n\n"
        "读取 `reports/wordcount.json`，以 `[\\u4e00-\\u9fff]` 口径逐文件实测，核对账本与磁盘是否一致。\n\n"
        "- 口径：仅汉字，不含标点、英文、代码\n"
        "- 事实源：`reports/wordcount.json`\n"
        "- 通过：EXIT=0；账实不符 EXIT=1\n"
    ),
    "target": (
        "## 达标门禁\n\n"
        "对 books/catalog.json 登记的全部书目分别执行目标字数硬门禁（TARGETS 逐本下界，篇幅由著者自主厘定、以 reports/wordcount.json 实测为准）；书目增删自动跟随单一事实源。\n\n"
        "- 未达标 EXIT=1，达标 EXIT=0\n"
        "- 绝不虚报、不注水、不以字符数冒充字数\n"
    ),
    "mdscan": (
        "## 空壳扫描\n\n"
        "`md_checker.py --all` 扫描全库 Markdown：空壳文件、标题层级、表格合法性。\n\n"
        "- 通过：EXIT=0 表示扫描正常完成；空壳数如实显示，PASS 不等于零空壳\n"
        "- 覆盖范围：全库书目 + articles/ + docs/\n"
    ),
    "anthology": (
        "## 合订本幂等\n\n"
        "`build_anthology.py --check` 校验合订本与分卷源一致、重生成零漂移。\n\n"
        "- 通过：EXIT=0\n"
    ),
    "formula": (
        "## 公式库自检\n\n"
        "实跑《智慧工厂》随书公式库 `smart_factory_formulas.py` 的断言用例。\n\n"
        "- 通过：全部断言 PASS、EXIT=0\n"
    ),
}

_REQUIRED_SCRIPTS = {
    "wordcheck": SCRIPTS_DIR / "wordcount.py",
    "target": SCRIPTS_DIR / "wordcount.py",
    "mdscan": SCRIPTS_DIR / "md_checker.py",
    "anthology": SCRIPTS_DIR / "build_anthology.py",
    "formula": NOVABOOK_ROOT / "books/book20261129_01/code/formulas/smart_factory_formulas.py",
}

_TOOL_ARGS = {
    "wordcheck": ["--check"],
    "target": ["--target", "all"],
    "mdscan": ["--all"],
    "anthology": ["--check"],
    "formula": [],
}

# 编书指挥中心专用门禁（不进工具台 TOOLS，避免工具台清单膨胀）。
# facility 只读；buildbook 会写合订本生成物，UI 侧必须二次确认，且零发布动作。
COMMAND_GATES = {
    "facility": {
        "name": "设施巡检",
        "cmd": "md_checker.py --all",
        "script": SCRIPTS_DIR / "md_checker.py",
        "args": ["--all"],
        "readonly": True,
        "doc": "扫描全库 Markdown（全库书目 + articles/ + docs/）：空壳文件、标题层级、表格合法性；只读，EXIT=0 表示扫描正常完成，空壳数如实显示（存量已登记，PASS 不等于零空壳）。",
    },
    "buildbook": {
        "name": "合订本构建",
        "cmd": "build_book.py --book {book} --fast --no-docx",
        "script": SCRIPTS_DIR / "build_book.py",
        "args": ["--book", "{book}", "--fast", "--no-docx"],
        "readonly": False,
        "doc": "按 --fast --no-docx 重生成指定书的合订本（本地生成物，零漂移即无变更）；不触 PDF/DOCX，零发布动作。",
    },
    "buildpdf": {
        "name": "出书 · PDF",
        "cmd": "build_book.py --book {book} --no-docx",
        "script": SCRIPTS_DIR / "build_book.py",
        "args": ["--book", "{book}", "--no-docx"],
        "readonly": False,
        "require_anthology": True,
        "doc": "出格式路径（非 --fast）：合订本已存在则跳过合并、直接复用，绝不重新生成合订本；--no-docx 只出 PDF。零发布动作。",
    },
    "builddocx": {
        "name": "出书 · DOCX",
        "cmd": "build_book.py --book {book} --no-pdf",
        "script": SCRIPTS_DIR / "build_book.py",
        "args": ["--book", "{book}", "--no-pdf"],
        "readonly": False,
        "require_anthology": True,
        "doc": "出格式路径（非 --fast）：合订本已存在则跳过合并、直接复用，绝不重新生成合订本；--no-pdf 只出 DOCX。零发布动作。",
    },
}

# 工作室设施定制图：全部来自磁盘事实（is_file / is_dir 实判），不臆造。
FACILITIES = [
    {"name": "字数账本", "path": "reports/wordcount.json", "role": "唯一事实源 · 实测汉字", "icon": "count"},
    {"name": "字数机检", "path": "scripts/wordcount.py", "role": "--check / --target all", "icon": "count"},
    {"name": "设施巡检", "path": "scripts/md_checker.py", "role": "--all / --gui 报表", "icon": "scan"},
    {"name": "合订本构建", "path": "scripts/build_book.py", "role": "--fast / --no-docx / --no-pdf / --gui", "icon": "book"},
    {"name": "合订本幂等", "path": "scripts/build_anthology.py", "role": "--check 零漂移", "icon": "book"},
    {"name": "报表查看器", "path": "scripts/build_book_viewer", "role": "NovaCard + NovaMarkdown", "icon": "info"},
    {"name": "工作室资源", "path": "src/nova_book/resources", "role": "qrc 内存资源 · 徽标/图标/头像；封皮轮播直读 images/ 原图", "icon": "target"},
    {"name": "订书台", "path": "directives", "role": "订书单落盘 · registry 台账 · 著书骨架", "icon": "directive"},
    {"name": "六部巨著", "path": "books", "role": "分卷源 + 合订本", "icon": "book"},
]

# 工作树变更历史（来自当日日志史实，非实时 git 状态；发布归 CSA）。
HISTORY = [
    {"tag": "12-03", "text": "CSA 15:5x 拍板「③ 出书选书区改 NovaTable」：红框双行 ListView 书单换成 NovaTable，每行加「合订本 / PDF / DOCX」三个行内按钮；合订本已存在（磁盘实判 77/77）则「合订本」按钮不可用，PDF/DOCX 走出格式路径跳过生成合订本。后端 build_book.py additive --no-pdf、COMMAND_GATES 新增 buildpdf(--no-docx)/builddocx(--no-pdf)，两者带 require_anthology 前置校验；studio.books 新增 mergedExists 实判字段。"},
    {"tag": "12-03", "text": "CSA 13:4x 拍板「封皮轮播改读项目根 images/」：两层资产合一，77 张 1536×2048 全尺寸原图以 file:/// URL 直供 NovaCarousel，库组件 PreserveAspectCrop 自动等比裁剪铺满；resources/images/ 71 张 480×640 缩略与 qrc 22 条封面别名物理删除，nova-avatar.svg 迁 resources/icons/ 保账户头像，resources_rc.py 重编译后仅 6 项固定资源。旧扁平判断致 covers 恒空（轮播空白）一并修复。"},
    {"tag": "11-29", "text": "CSA 19:22 编撰书籍指令逻辑落地：下达编书指令 → NovaDialog（NovaMarkdown 预览 md）二次确认 → 点「确定并下单」才原子写盘 directives/order<时间戳>.md；QFileSystemWatcher 监视目录，registry.json 状态机（pending→registered→drafted→done）幂等登记、著书骨架产物到 directives/work/，回执回 ① 行报表。订单产物不写 books/、不计入三书汉字账本、零发布动作（归 CSA）。"},
    {"tag": "11-29", "text": "CSA 16:12 逐处打磨：① 编书行按钮行并入「封皮首创」NovaCheckbox（指令单新增封皮要素）；② 校书三书信息改「书名在上、字数/进度条/达标在下」并收窄，腾出空间加封皮图片轮播（NovaCarousel）。CSA 16:15 追加确认封面走 qrc 内存资源 → resources/images/ 派生 480×640 缩略图（原 nova-book/images/ 是 CSA 文件、被 5 处卷首/合订本引用，只读不移动），make_covers.py 固化派生关系、qrc 登记重编译，运行时零磁盘读取。"},
    {"tag": "11-29", "text": "CSA 15:04 逐处打磨（真机截图批注）：① 三个状态标签（待下达 / 巡检·PASS / 待构建）从卡片右上角横条改为右边缘细长竖排，删掉每行 26px 标题行让出约 100px 垂直空间还给表单/报表；② md_checker 伪表格在 bridge.run_gate 里转成规范 GFM 表格、回打磨 NovaMarkdown 表格单元格垂直居中，修「表格丑陋对不齐」；③ 回库组件打磨 NovaInput（TextInput 垂直居中 + 字号 14→15）落实红字批注「垂直居中，字大些」。"},
    {"tag": "11-29", "text": "CSA 定调 Dogfooding 与品质阶梯：自己的组件自己先用；每个组件都不封版、常驻打磨期，要「能用 → 好(hǎo)用 → 好(hào)用/喜欢用」，即 CARF 循环回到 C 把标准顶到天花板（辨析：包版本发布如 1.11.0 是发行节奏，组件品质永不宣布完工，两者不冲突）。"},
    {"tag": "11-29", "text": "指挥中心按 CSA 拍板回到垂直三行：① 编书（下达指令）② 校书（巡架稽核：md_checker 设施巡检 + 编书进度情况）③ 出书（build_book 合订成书）；三行各带独立 NovaMarkdown 报表，结果就近呈现，推翻上一轮「上二下一」结论（如实登记、史料不回改）。"},
    {"tag": "11-29", "text": "指挥中心提为默认首页（开门见山）；曾改「上二下一」布局（报表独占整行宽度，后被 CSA 改判垂直三行）；7 处手写卡片包装全部换为 NovaCardSection；输入框 standout+rounded 去 dense；回去打磨 NovaCardSection（column.height）与 NovaField（outlineStrong + label 缺口），147 面零漂移；修 NovaChip filled/outlined 互斥误用。"},
    {"tag": "11-29", "text": "工作室升级为编书指挥中心（指令下达 / 设施定制图 / 合订本构建）；亮暗按钮移右上角并定为跨窗口约定；回 pyside-nova 打磨 NovaCard（移除 Qt 6.12 不可用的 MultiEffect，147 面零漂移）。"},
    {"tag": "11-29", "text": "工作室迁入 src 布局；启用专属暗色（默认）、新星启卷徽标与 qrc 应用图标（NovaStudio）。"},
    {"tag": "11-29", "text": "确立「小诺(Nova)AI 出版社」身份；著者唯一署名小诺(Nova)，CSA 编委/发布。"},
    {"tag": "11-29", "text": "《智慧工厂》(book20261129_01) 成书 100,064 汉字 / 30 篇，合订本零漂移。"},
    {"tag": "11-29", "text": "book20261128_01 封版 825,404 汉字，合订本追平分卷源，54 项改动已提交工作树。"},
    {"tag": "11-29", "text": "三份 parity 提案归位 pyside-nova/proposals/，仍未入仓，发布归 CSA。"},
]


def _python() -> str:
    """用当前解释器跑脚本（工作室自身跑在该解释器下）。"""
    return sys.executable


class StudioBridge:
    """纯 Python 数据对象；QML 侧用 QVariantMap 包装（见 main.py）。

    不继承 QObject：所有动作经 main.py 的 QObject 门面转发，避免信号/线程
    与 contextProperty 生命周期耦合。
    """

    def __init__(self) -> None:
        self._ledger = self._load_ledger()
        self.books = self._build_books()
        self.metrics = self._build_metrics()
        self.tools = self._build_tools()
        self.facilities = self._build_facilities()
        self.covers = self._build_covers()
        self.history = [{"tag": h["tag"], "text": h["text"]} for h in HISTORY]

    # ── 数据派生 ────────────────────────────────────────────────
    def _load_ledger(self) -> dict:
        path = NOVABOOK_ROOT / "reports/wordcount.json"
        if not path.is_file():
            return {}
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def _build_books(self) -> list[dict]:
        out: list[dict] = []
        for book_id in CATALOG_IDS:  # T81-⑥：单一事实源，消除硬编码 7
            row = self._ledger.get(book_id)
            if not isinstance(row, dict):
                continue
            meta = BOOK_META.get(book_id, {})
            total = int(row.get("source_total", 0))
            target = int(row.get("target", 1))
            merged = row.get("merged") or {}
            out.append({
                "id": book_id,
                "title": meta.get("title", book_id),
                "subtitle": meta.get("subtitle", ""),
                "volumes": meta.get("volumes", ""),
                "han": total,
                "target": target,
                "gap": int(row.get("gap", 0)),
                "reached": bool(row.get("reached", False)),
                "files": int(row.get("source_file_count", 0)),
                "mergedHan": int(merged.get("han", 0)),
                "mergedExists": (ARTICLE_ASSET_ROOT / anthology_rel(book_id)).is_file(),
                "ratio": round(total / target * 100, 1) if target else 0.0,
                "accent": meta.get("accent", "#5B6EF5"),
                "cover": f"books/{book_id}" if book_id != "book20261127_01" else f"books/{book_id}/00_卷首",
            })
        return out

    def _build_metrics(self) -> dict:
        total = sum(b["han"] for b in self.books)
        target = sum(b["target"] for b in self.books)
        reached = sum(1 for b in self.books if b["reached"])
        gap = sum(b["gap"] for b in self.books)
        merged_ok = sum(1 for b in self.books if b["mergedHan"] == b["han"] and b["han"] > 0)
        return {
            "totalHan": total,
            # 供 UI 直接展示：QML 里 int 会退化成 double，`toLocaleString()` 输出
            # `1.55155e+06`（顶栏藏书胶囊实测），千分位改由 Python 侧定型。
            "totalHanText": f"{total:,}",
            "totalTarget": target,
            "reached": reached,
            "bookCount": len(self.books),
            "gap": gap,
            "mergedOk": merged_ok,
            "ratio": round(total / target * 100, 1) if target else 0.0,
        }

    def _build_tools(self) -> list[dict]:
        out = []
        for t in TOOLS:
            script = _REQUIRED_SCRIPTS.get(t["id"])
            out.append({
                "id": t["id"],
                "name": t["name"],
                "icon": t["icon"],
                "desc": t["desc"],
                "cmd": t["cmd"],
                "available": bool(script and script.is_file()),
            })
        return out

    # ── 设施定制图 ─────────────────────────────────────────────
    def _build_facilities(self) -> list[dict]:
        out = []
        for f in FACILITIES:
            path = NOVABOOK_ROOT / f["path"]
            out.append({
                "name": f["name"],
                "path": f["path"],
                "role": f["role"],
                "icon": f["icon"],
                "available": path.is_file() or path.is_dir(),
            })
        return out

    # ── 封皮轮播（项目根 images/ 全尺寸原图 · 一书一封皮）──────
    def _build_covers(self) -> list[dict]:
        """磁盘实判 ``<nova-book>/images/YYYY/MM/DD/<name>`` → 轮播数据（零编造）。

        12-03 13:4x 现行（CSA 拍板「轮播改读项目根 images/」）：两层资产合一，
        卷首 / 合订本 / UI 轮播统一读同一份 1536×2048 全尺寸原图。``url`` 为
        ``Path.as_uri()`` 派生的 ``file:///`` 本地 URL，QML ``Image`` 直读，
        ``NovaCarouselSlide`` 默认 ``PreserveAspectCrop`` 自动等比裁剪铺满
        （缩放语义保持库组件默认，零改 pyside-nova 冻结面）。
        ``asset`` 与 ``src`` 同值、保留字段以兼容既有消费者；``origin`` 如实
        区分 ``generated`` / ``csa``。缺图则跳过（不臆造占位），自检兜底。
        〔11-29~12-02 各时点「qrc 缩略 / 两层分工」为史料，见文件头，逐字不回改。〕
        """
        out: list[dict] = []
        for name, book_id in COVER_SOURCES:
            rel = cover_image_rel(name)
            full = COVER_ASSET_ROOT / rel
            if not full.is_file():
                continue
            meta = BOOK_META[book_id]
            out.append({
                "name": meta["title"],
                "bookId": book_id,
                "bookTitle": meta["title"],
                "bookIndex": f"{len(out) + 1}/{len(COVER_SOURCES)}",
                "src": f"{COVER_ASSET_REL}/{rel}",
                "origin": "generated" if name in COVER_PROGRAMMATIC else "csa",
                "asset": f"{COVER_ASSET_REL}/{rel}",
                "url": full.as_uri(),
            })
        return out

    # ── QML 可调用 ─────────────────────────────────────────────
    def tool_doc(self, gate_id: str) -> str:
        if gate_id in COMMAND_GATES:
            g = COMMAND_GATES[gate_id]
            return f"## {g['name']}\n\n`{g['cmd']}`\n\n{g['doc']}\n"
        return TOOL_DOCS.get(gate_id, "## 门禁\n\n无说明。")

    def run_gate(self, gate_id: str, arg: str = "") -> tuple[str, bool]:
        """同步运行门禁，返回（转译后的 Markdown, 是否成功）。

        由 main.py 的 QObject 门面放到后台线程执行，不阻塞 UI。
        arg 仅用于 COMMAND_GATES 的 {book} 占位（buildbook 选书，白名单钳制）。
        """
        if gate_id in COMMAND_GATES:
            g = COMMAND_GATES[gate_id]
            script = g["script"]
            book = arg if arg in CATALOG_IDS else CATALOG_IDS[0]
            args = [a.replace("{book}", book) for a in g["args"]]
            name = g["name"]
            cmd_text = g["cmd"].replace("{book}", book)
            # 12-03 15:5x：出格式门禁硬保证「跳过生成合订本」——合订本缺失时
            # 直接拒绝，绝不落到 resolve_anthology 的 merge_markdown 分支。
            if g.get("require_anthology"):
                anth = ARTICLE_ASSET_ROOT / anthology_rel(book)
                if not anth.is_file():
                    return (f"> 合订本不存在：`{anthology_rel(book)}`。\n\n"
                            f"PDF / DOCX 一律复用已有合订本、不重新合并；"
                            f"请先点该行「合订本」生成后再试。\n"), False
        else:
            script = _REQUIRED_SCRIPTS.get(gate_id)
            args = _TOOL_ARGS.get(gate_id, [])
            name = next((t["name"] for t in TOOLS if t["id"] == gate_id), gate_id)
            cmd_text = next((t["cmd"] for t in TOOLS if t["id"] == gate_id), gate_id)
        if script is None or not script.is_file():
            return f"> 门禁脚本不存在：{script}\n", False
        cmd = [_python(), str(script), *args]
        env = dict(os.environ)
        env.setdefault("PYTHONIOENCODING", "utf-8")
        try:
            proc = subprocess.run(
                cmd, capture_output=True, cwd=str(NOVABOOK_ROOT),
                env=env, timeout=120, check=False,
            )
            raw = proc.stdout.decode("utf-8", errors="replace")
            err = proc.stderr.decode("utf-8", errors="replace")
            ok = proc.returncode == 0
        except subprocess.TimeoutExpired:
            raw, err, ok = "", "门禁超时（120s）", False
        except OSError as exc:
            raw, err, ok = "", f"门禁启动失败：{exc}", False

        text = _ANSI_RE.sub("", raw).replace("\r\n", "\n").replace("\r", "\n")
        lines = [ln.rstrip() for ln in text.split("\n") if ln.strip()]
        body = _console_to_md(lines) if lines else "- （无 stdout）"
        if err.strip():
            body += "\n\n### stderr\n\n```\n" + err.strip()[:4000] + "\n```"
        status = "PASS" if ok else "FAIL"
        header = (
            f"# {name} · {status}\n\n"
            f"> 命令：`{cmd_text}` · 退出码 {'0' if ok else '非 0'}\n\n"
        )
        return header + body + "\n", ok


_RULE_RE = re.compile(r"^[-=\s]{8,}$")


def _is_rule(line: str) -> bool:
    """CLI 伪表格的横线分隔行（如 md_checker 输出的 ----------）。"""
    return bool(_RULE_RE.match(line.strip()))


def _md_cell(s: str) -> str:
    """GFM 单元格：转义竖线与反斜杠，去掉 CLI 的空格填充。"""
    return s.strip().replace("\\", "\\\\").replace("|", "\\|")


def _console_to_md(lines: list[str]) -> str:
    """把 CLI stdout 转成结构化 Markdown。

    md_checker.py --all 等工具输出的是「空格填充 + 竖线分隔 + 横线分隔」的
    伪表格。若逐行转成 `- 列表项`，管道符在比例字体下散列、完全不对齐
    （CSA 11-29 15:04 真机反馈「md 表格丑陋、对不齐」）。此处识别连续含
    竖线的行块，转成规范 GFM 表格（补 `| --- |` 分隔行、trim 各格、跳过
    横线行），NovaMarkdown 的 tableGrid 才会渲染出真正对齐的网格。
    其余行仍按列表项呈现，零信息丢失；孤立竖线行不会被误判成表格。

    表格优先：CLI 的进度提示 / 日志行价值低于结构化结果，统一放表格之后。
    校书矮行报表（可视高仅约 170px）首屏因此能看到表头 + 数据行，
    而不会被「正在扫描…」挤到只剩一行表头（11-29 好用层打磨）。
    """
    tables: list[str] = []
    notes: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        ln = lines[i]
        if _is_rule(ln):
            i += 1
            continue
        if "|" in ln:
            block: list[list[str]] = []
            j = i
            while j < n:
                if _is_rule(lines[j]):
                    j += 1
                    continue
                if "|" not in lines[j]:
                    break
                block.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
                j += 1
            widths = {len(r) for r in block}
            if len(block) >= 2 and len(widths) == 1 and min(widths) >= 2:
                cols = widths.pop()
                t = ["| " + " | ".join(_md_cell(c) for c in block[0]) + " |",
                     "| " + " | ".join("---" for _ in range(cols)) + " |"]
                for r in block[1:]:
                    t.append("| " + " | ".join(_md_cell(c) for c in r) + " |")
                tables.append("\n".join(t))
                i = j
                continue
        notes.append("- " + _md_escape(ln))
        i += 1
    parts = tables[:]
    if notes:
        parts.append("\n".join(notes))
    return "\n\n".join(parts).rstrip() + "\n"


def _md_escape(line: str) -> str:
    """把控制台行安全嵌入 Markdown 列表项，避免 leading `#`/`|` 破坏结构。"""
    return line.replace("\\", "\\\\").replace("`", "\\`")

    # 返回值的 ANSI 已在调用处剥离


def _project_meta() -> dict:
    """发布元数据唯一事实源 = pyproject.toml（开发态读盘、安装态回退默认值）。

    不在 QML 硬编码版本号 / 仓库地址：升版只改 pyproject.toml，账户菜单自动跟随。
    安装态兜底常量与 pyproject.toml 同步（T50-B 校准），仅在无盘可读时生效。
    """
    meta = {
        "name": "nova-book", "version": "0.3.0",
        "homepage": "", "repository": "", "issues": "",
    }
    try:
        if sys.version_info >= (3, 11):
            import tomllib
        else:
            import tomli as tomllib
        with (find_root() / "pyproject.toml").open("rb") as f:
            project = tomllib.load(f).get("project", {})
        meta["name"] = project.get("name", meta["name"])
        meta["version"] = project.get("version", meta["version"])
        urls = project.get("urls", {})
        for key in ("Homepage", "Repository", "Issues"):
            meta[key.lower()] = urls.get(key, "")
    except (OSError, ValueError, TypeError):
        pass  # 安装态无 pyproject.toml：用包元数据默认值，不崩 UI
    return meta


def version_info() -> dict:
    """账户菜单展示的版本 / GitHub / PyPI 信息（只读，零发布动作）。"""
    meta = _project_meta()
    repo = meta["repository"] or meta["homepage"]
    slug = repo.rstrip("/").split("/")[-2:] if repo else []
    return {
        "version": meta["version"],
        "versionLabel": "v" + meta["version"],
        "package": meta["name"],
        "github": repo,
        "githubLabel": "/".join(slug) if len(slug) == 2 else "未配置",
        "pypi": "https://pypi.org/project/" + meta["name"] + "/",
        "issues": meta["issues"],
        "boundary": "T81 发布权已移交小诺（nova-forge git / pypi）· 工作室只展示信息，不生成升版指令、不执行",
    }


def press_manifest() -> dict:
    """出版社身份与发布边界（与 PUBLISHER.md / docs/PUBLISH.md 同源）。"""
    return {
        "press": "小诺（Nova）AI 出版社",
        "author": "小诺（Nova）",
        "editorial": "CSA（方向 / 标准 / 验收）· T81 发布权移交小诺",
        "motto": "小诺著书，天下无双。 封神既定，再无同章。",
        # 著作寄语：唯一品牌事实源 = nova-book/docs/PUBLISH.md「十、著作寄语重定」。
        # T80（CSA 12-02 01:4x 明示「著作寄语同步到 UI 徽标」）：motto 由工作室口号
        # 校准为现行著作寄语中文两句，仍按空格拆两段注入 NovaBanner 三槽（左前半 /
        # 中工作室徽标 / 右后半，QML 零硬编码）；epigram 同步为中英双语四句全文，
        # 只改门面取值、组件结构与 QML 一律零改动。
        # verify_studio.py §27/§29 做双源机检（现行呈现口径见其文档字符串）。
        "epigram": "小诺著书，天下无双。／封神既定，再无同章。／With Nuo's authorship, an unparalleled masterpiece is forged.／Once sealed, no identical chapter shall ever exist.",
        "boundary": "commit / push / tag / PyPI / 站点上线 —— T81 起由小诺经 nova-forge git / pypi 执行；工作室只做本地事实核对、门禁运行与呈现。",
        "method": "构想 · 实现 · 打磨 · 封版（CARF） · 六维：功能 / 质量 / 观感 / 友好度 / 四性",
        "dogfooding": "吃自己的狗粮：自家应用优先使用自家 pyside-nova 库组件，在真实使用中验收、发现问题、反哺打磨。",
        "quality": "组件常驻打磨期、不封版；品质阶梯「能用 → 好(hǎo)用 → 好(hào)用 / 喜欢用」，即 CARF 循环回到 C 把标准顶到天花板。",
        "versionNote": "包版本发布（如 1.11.0 tag）是发行节奏，不等于组件品质封版；组件永不宣布完工。",
        "ledger": "reports/wordcount.json（唯一事实源）· 生成物禁手改 · 实测零虚报",
    }
