# src/nova_book/studio/main.py
"""小诺工作室（Nova Studio）启动入口 —— 小诺（Nova）AI 出版社的桌面操作台。

运行::

    python -m nova_book.studio.main                 # 包模式（PYTHONPATH=src）
    python src/nova_book/studio/main.py             # 脚本模式
    nova-studio                                     # 安装后的 console script
    python -m nova_book.studio.main --verify        # 离屏自检 + 七张截图
    python -m nova_book.studio.main --dump-data     # 只打印注入 QML 的数据快照

架构：纯 Python 数据桥（bridge.py）+ QML 视图（qml/Main.qml）+ qrc 资源
（resources_rc.py，由 pyside6-rcc 从 resources/resources_rc.qrc 编译，禁手改）。
数据零编造：书目 / 字数 / 达标来自 reports/wordcount.json；门禁运行真实 CLI。
零发布动作：T81 起发布由小诺经 nova-forge git / pypi 执行，本应用不提供发布按钮。

坑位规避：
* 42：单引擎 init_nova(engine)。
* 66：__package__ 双模式导入，无 __main__.py，禁 try/except 吞导入错。
* 70：QVariantList 用 QVariantMap 元素，QML 不依赖 Array.isArray()。
* 71/81：QML 页内 clip + 显式尺寸 Item，不绑自身 visible。
* 77：setContextProperty 须留 Python 强引用。
* 84：Windows 任务栏图标按 exe+AppUserModelID 缓存 → 设 AppID + load 后 setIcon。
* 85：QML 徽标用 Image，应用图标用 QIcon，两者分层不互换。
* 86：暗色主题下 Windows 原生标题栏仍是浅色，须 DWM immersive dark mode
      随主题同步（QML 只能改客户区，改不到系统非客户区）。
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parent
QML_DIR = STUDIO_DIR / "qml"


def find_root() -> Path:
    """向上探测 nova-book 根（锚：pyproject.toml + reports/wordcount.json）。"""
    for p in (STUDIO_DIR, *STUDIO_DIR.parents):
        if (p / "pyproject.toml").is_file() and (p / "reports" / "wordcount.json").is_file():
            return p
    return STUDIO_DIR.parents[2]  # src/nova_book/studio → nova-book


NOVABOOK_ROOT = find_root()


def find_nova_src() -> Path:
    """向上探测 pyside-nova 的 src 目录（init_nova 需要）。"""
    for candidate in (STUDIO_DIR, *STUDIO_DIR.parents):
        for rel in (("src", "pyside_nova"), ("pyside-nova", "src", "pyside_nova")):
            probe = candidate.joinpath(*rel, "__init__.py")
            if probe.is_file():
                return probe.parent.parent
    return NOVABOOK_ROOT.parent / "pyside-nova" / "src"


NOVA_SRC = find_nova_src()
if str(NOVA_SRC) not in sys.path:
    sys.path.insert(0, str(NOVA_SRC))
if not __package__ and str(STUDIO_DIR) not in sys.path:
    sys.path.insert(0, str(STUDIO_DIR))

# qrc 资源编译产物：模块级 qInitResources()，import 即注册（禁手改）。
if __package__:
    from . import bridge as studio_bridge
    from . import directives as order_core
    from . import resources_rc  # noqa: F401
else:
    import bridge as studio_bridge
    import resources_rc  # noqa: F401

    import directives as order_core

from PySide6.QtCore import (  # noqa: E402
    Q_ARG,
    Property,
    QFileSystemWatcher,
    QMetaObject,
    QObject,
    Qt,
    QTimer,
    Signal,
    Slot,
)
from PySide6.QtGui import QGuiApplication, QIcon  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from pyside_nova import init_nova

_SINGLE_KEY = "nova_studio_single_instance"
_APP_ID = "NovaPress.NovaStudio.1"
_ICON_ICO = ":/nova_book/studio/icons/nova-studio.ico"
_ICON_PNG = ":/nova_book/studio/icons/nova-studio.png"

# Windows DWMWA_USE_IMMERSIVE_DARK_MODE：20（1903+）/ 19（早期 1809 预览）。
_DWM_DARK_MODE_ATTRS = (20, 19)


def set_titlebar_dark(root, is_dark: bool) -> bool:
    """系统标题栏跟随主题（坑位 86）。

    QML 只能改客户区；Windows 原生非客户区标题栏由 DWM 绘制，需用
    DwmSetWindowAttribute 显式切换 immersive dark mode。非 Windows / 离屏
    平台（无真实 HWND）静默返回 False，不影响门禁。
    """
    if sys.platform != "win32":
        return False
    try:
        import ctypes

        hwnd = ctypes.c_void_p(int(root.winId()))
        value = ctypes.c_int(1 if is_dark else 0)
        dwmapi = ctypes.windll.dwmapi  # noqa
        for attr in _DWM_DARK_MODE_ATTRS:
            hr = dwmapi.DwmSetWindowAttribute(
                hwnd, ctypes.c_uint(attr), ctypes.byref(value), ctypes.sizeof(value)
            )
            if hr == 0:
                return True
    except (AttributeError, OSError, TypeError, ValueError):
        pass
    return False


class StudioFacade(QObject):
    """QML 门面：只读属性 + 异步门禁 / 订书单信号 + 目录监视 + 标题栏同步。"""

    # 信号名是 QML Connections 的 onGateStarted / onGateFinished 契约，禁改 snake_case。
    gateStarted = Signal(str)  # noqa: N815
    gateFinished = Signal(str, str, bool)  # noqa: N815
    orderStarted = Signal(str)  # noqa: N815 - 订书单已落盘（二次确认后）
    orderFinished = Signal(str, str, bool)  # noqa: N815 - 登记/著书完成，md 回报表
    ordersChanged = Signal()  # noqa: N815 - orders Property 刷新通知

    def __init__(self, parent: QObject | None = None, order_root: Path | None = None) -> None:
        super().__init__(parent)
        self._data = studio_bridge.StudioBridge()
        self._manifest = studio_bridge.press_manifest()
        self._running: set[str] = set()
        self._window = None
        # 订书流水线：root 可注入（自检用临时目录，零污染真实 directives/）。
        self._order_root = order_root or order_core.NOVABOOK_ROOT
        self._watcher = None
        self._debounce = None
        self._pending: set[str] = set()
        self._order_running: set[str] = set()
        self._retries: dict[str, int] = {}
        self._watch_enabled = False

    def bind_window(self, root) -> None:
        """load 后绑定顶层窗口，供 setDark 同步系统标题栏（Python 强引用，坑位 77）。"""
        self._window = root

    @Slot(bool)
    def setDark(self, is_dark: bool) -> None:
        """QML 主题切换统一入口：客户区由 QML 改，系统标题栏由 DWM 改。"""
        if self._window is not None:
            set_titlebar_dark(self._window, is_dark)

    # ── 只读属性 ──────────────────────────────────────────────
    @Property("QVariantList", constant=True)
    def books(self) -> list[dict]:
        return self._data.books

    @Property("QVariantMap", constant=True)
    def metrics(self) -> dict:
        return self._data.metrics

    @Property("QVariantList", constant=True)
    def tools(self) -> list[dict]:
        return self._data.tools

    @Property("QVariantList", constant=True)
    def facilities(self) -> list[dict]:
        return self._data.facilities

    @Property("QVariantList", constant=True)
    def history(self) -> list[dict]:
        return self._data.history

    @Property("QVariantList", constant=True)
    def covers(self) -> list[dict]:
        """封皮轮播：项目根 images/ 全尺寸原图的 file:/// URL（磁盘实判，零编造）。"""
        return self._data.covers

    @Property("QVariantMap", constant=True)
    def manifest(self) -> dict:
        return self._manifest

    @Property("QVariantMap", constant=True)
    def versionInfo(self) -> dict:
        """账户菜单的版本 / GitHub / PyPI 信息（唯一事实源 pyproject.toml）。"""
        return studio_bridge.version_info()

    @Property(bool, constant=True)
    def ledgerReady(self) -> bool:
        return bool(self._data.books)

    @Property("QVariantMap", notify=ordersChanged)
    def orders(self) -> dict:
        """订书台快照（台账 GFM + 计数），deliverOrder 里 emit ordersChanged 刷新。"""
        return order_core.orders_summary(self._order_root)

    # ── 槽 ────────────────────────────────────────────────────
    @Slot(str, result=str)
    def toolDoc(self, gate_id: str) -> str:
        return self._data.tool_doc(gate_id)

    @Slot(str, str, result=str)
    def artifactUrl(self, book_id: str, name: str) -> str:
        """合订本同目录下产物的 ``file:///`` URL；名非法或文件不存在一律空串。

        完成条「点标题打开产物」的唯一路径来源：QML 不拼路径、不猜目录，
        目录口径完全复用 ``bridge.anthology_rel``（与生成器同源，零硬编码）。
        只接受纯文件名（``Path(name).name == name``），挡路径穿越。
        """
        safe = Path(str(name)).name
        if not safe or safe != name:
            return ""
        try:
            rel = studio_bridge.anthology_rel(book_id)
        except ValueError:
            return ""
        target = (studio_bridge.ARTICLE_ASSET_ROOT / rel).parent / safe
        return target.as_uri() if target.is_file() else ""

    @Slot(str, str, bool)
    def deliverResult(self, gate_id: str, md: str, ok: bool) -> None:
        """主线程槽：后台线程算出的门禁结果排回主线程后再 emit。

        Python 后台线程直接 emit 给 QML Connections 不可靠（实测 gateBusy
        卡在「运行中」），必须经 QueuedConnection 回主线程。
        """
        self.gateFinished.emit(gate_id, md, ok)
        self._running.discard(gate_id)

    @Slot(str)
    @Slot(str, str)
    def runGate(self, gate_id: str, arg: str = "") -> None:
        """启动门禁；arg 为指挥中心 build book 的选书参数（其余门禁忽略）。

        两个 Slot 重载让 QML 既能 `runGate(id)` 也能 `runGate(id, book)`。
        """
        if gate_id in self._running:
            return
        self._running.add(gate_id)
        self.gateStarted.emit(gate_id)

        def worker() -> None:
            try:
                md, ok = self._data.run_gate(gate_id, arg)
            except Exception as exc:  # noqa: BLE001 - 门禁线程不让异常崩 UI
                md, ok = f"> 门禁执行异常：{type(exc).__name__}: {exc}\n", False
            QMetaObject.invokeMethod(
                self,
                "deliverResult",
                Qt.QueuedConnection,  # type: ignore[arg-type]
                Q_ARG(str, gate_id),
                Q_ARG(str, md),
                Q_ARG(bool, ok),
            )

        threading.Thread(target=worker, name=f"gate-{gate_id}", daemon=True).start()

    # ── 订书单流水线：二次确认落盘 → 目录监视 → 登记 → 著书 ──────
    # 纪律：① 只有 QML 对话框「确定并下单」才调 placeOrder，取消 / ESC /
    # 遮罩零落盘；② watcher 由 startWatching() 显式启动，--verify 不启动，
    # 自检改用独立临时 facade，真实 directives/ 零污染；③ 后台线程算完
    # 经 QueuedConnection 回主线程 emit（与门禁同一条纪律，坑位 77）。
    @Slot(str, str, str, str, str, bool, result=str)
    def placeOrder(
        self, title: str, words: str, author: str, shape: str, desc: str, cover_first: bool
    ) -> str:
        """原子落盘订书单，返回 order_id（失败返回空串）。"""
        fields = {
            "title": str(title),
            "words": str(words),
            "author": str(author),
            "shape": str(shape),
            "desc": str(desc),
            "cover_first": bool(cover_first),
        }
        try:
            _path, oid, _payload = order_core.write_order(self._order_root, fields)
        except (OSError, ValueError, TypeError) as exc:
            self.orderStarted.emit("")
            self.orderFinished.emit("", f"> 订书单落盘失败：{type(exc).__name__}: {exc}\n", False)
            return ""
        self.orderStarted.emit(oid)
        self._enqueue_scan()  # 真机等 watcher 触发；自检模式同步排队保证闭环
        return oid

    @Slot()
    def startWatching(self) -> None:
        """显式启动目录监视（真机 main() 调用；--verify 不调用，零污染）。"""
        if self._watch_enabled:
            return
        d = order_core.directives_dir(self._order_root)
        d.mkdir(parents=True, exist_ok=True)
        self._watcher = QFileSystemWatcher(self)
        self._watcher.addPath(str(d))
        self._watcher.directoryChanged.connect(self._on_dir_changed)
        self._watcher.fileChanged.connect(self._on_file_changed)
        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(220)  # 去抖：等原子写 / 写入稳定再读
        self._debounce.timeout.connect(self._flush_pending)
        self._watch_enabled = True
        self._enqueue_scan()

    def _on_dir_changed(self, _path: str) -> None:
        self._enqueue_scan()

    def _on_file_changed(self, path: str) -> None:
        name = Path(path).name
        if order_core.ORDER_RE.match(name):
            self._pending.add(Path(path).stem)
        self._enqueue_scan()

    def _enqueue_scan(self) -> None:
        """扫描未处理订单并去抖排队（幂等，重复触发合并成一次）。"""
        try:
            for oid, _data in order_core.scan_pending(self._order_root):
                self._pending.add(oid)
            # 目录变更在部分 Windows 场景不够灵敏：把订单文件也纳入 fileChanged。
            if self._watcher is not None:
                for p in order_core.directives_dir(self._order_root).glob("order*.md"):
                    self._watcher.addPath(str(p))
        except (OSError, ValueError):
            return
        if not self._pending:
            return
        if self._debounce is not None:
            self._debounce.start()
        else:
            self._flush_pending()  # 未启动 watcher（自检）：同步跑一遍闭环

    def _flush_pending(self) -> None:
        if not self._pending:
            return
        oids = sorted(self._pending)
        self._pending.clear()
        for oid in oids:
            self._run_order(oid)

    def _run_order(self, oid: str) -> None:
        if oid in self._order_running:
            return
        self._order_running.add(oid)

        def worker() -> None:
            try:
                p = order_core.directives_dir(self._order_root) / f"{oid}.md"
                data = order_core.parse_order(p)
                if data is None:
                    md = f"> 订单 `{oid}` 尚未写完（缺结束标记 / 契约块），等待下一次变更…\n"
                    ok = False
                else:
                    entry = order_core.process_order(self._order_root, oid, data)
                    md = order_core.receipt_md(oid, entry, self._order_root)
                    ok = True
            except Exception as exc:  # noqa: BLE001 - 订单线程不让异常崩 UI
                md, ok = f"> 订单处理异常：{type(exc).__name__}: {exc}\n", False
            QMetaObject.invokeMethod(
                self,
                "deliverOrder",
                Qt.QueuedConnection,  # type: ignore[arg-type]
                Q_ARG(str, oid),
                Q_ARG(str, md),
                Q_ARG(bool, ok),
            )

        threading.Thread(target=worker, name=f"order-{oid}", daemon=True).start()

    @Slot(str, str, bool)
    def deliverOrder(self, oid: str, md: str, ok: bool) -> None:
        """主线程槽：登记/著书结果排回主线程后 emit。"""
        self._order_running.discard(oid)
        self.ordersChanged.emit()
        self.orderFinished.emit(oid, md, ok)
        # 自检未启动 watcher 时不重排，避免同步递归。
        if not ok and self._watch_enabled and self._debounce is not None:
            n = self._retries.get(oid, 0) + 1
            self._retries[oid] = n
            if n <= 5:
                self._pending.add(oid)
                self._debounce.start()


def snapshot() -> dict:
    data = studio_bridge.StudioBridge()
    return {
        "books": data.books,
        "metrics": data.metrics,
        "tools": data.tools,
        "facilities": data.facilities,
        "covers": data.covers,
        "history": data.history,
        "manifest": studio_bridge.press_manifest(),
        "orders": order_core.orders_summary(),
    }


def _app_icon() -> QIcon:
    icon = QIcon(_ICON_ICO)
    return icon if not icon.isNull() else QIcon(_ICON_PNG)


def _apply_app_icon(app: QGuiApplication, root) -> None:
    """应用图标：Qt 资源系统取图；Windows 需 AppUserModelID + load 后 setIcon（坑位 84）。"""
    icon = _app_icon()
    app.setWindowIcon(icon)
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(_APP_ID)
        except (AttributeError, OSError):
            pass
    try:  # noqa: SIM105 - root 未必是 QQuickWindow（离屏 / 版本差异），防御性吞异常
        root.setIcon(icon)
    except (AttributeError, TypeError):
        pass


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="小诺工作室 · Nova Studio（AI 出版社桌面操作台）")
    p.add_argument("--verify", action="store_true", help="离屏自检模式（定时退出 + 截图）")
    p.add_argument("--dump-data", action="store_true", help="打印注入 QML 的数据快照后退出")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.dump_data:
        print(json.dumps(snapshot(), ensure_ascii=False, indent=2))
        return 0

    if args.verify:
        if __package__:
            from . import verify_studio
        else:
            import verify_studio
        return verify_studio.run()

    app = QGuiApplication(sys.argv[:1])
    app.setApplicationName("小诺工作室 · Nova Studio")
    app.setOrganizationName("小诺（Nova）AI 出版社")
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(_APP_ID)
        except (AttributeError, OSError):
            pass

    from PySide6.QtNetwork import QLocalServer, QLocalSocket

    probe = QLocalSocket()
    probe.connectToServer(_SINGLE_KEY)
    if probe.waitForConnected(300):
        print("工作室已在运行，已置前（未新开窗口）。", file=sys.stderr)
        return 0
    QLocalServer.removeServer(_SINGLE_KEY)
    server = QLocalServer()
    server.listen(_SINGLE_KEY)

    facade = StudioFacade()  # 强引用（坑位 77）
    engine = QQmlApplicationEngine()
    init_nova(engine)
    ctx = engine.rootContext()
    ctx.setContextProperty("studio", facade)
    engine.load(str(QML_DIR / "Main.qml"))
    if not engine.rootObjects():
        print("QML 加载失败", file=sys.stderr)
        return 1

    root = engine.rootObjects()[0]
    _apply_app_icon(app, root)  # type: ignore[arg-type]
    facade.bind_window(root)  # type: ignore[arg-type]
    facade.startWatching()  # 订书台目录监视（真机专用；--verify 不启动，零污染）
    set_titlebar_dark(root, True)  # type: ignore[arg-type] # 启动即暗色：系统标题栏同步（坑位 86）
    server.newConnection.connect(lambda: (root.show(), root.raise_(), root.requestActivate()))  # type: ignore[arg-type]
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
