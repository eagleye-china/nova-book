# src/nova_book/studio/make_icons.py
"""从矢量徽标派生 PNG / ICO（生成物禁手改，跑本脚本重派生）。

唯一法源 = ``src/nova_book/resources/icons/nova-studio*.svg``。
产物 = 同目录 ``nova-studio.png`` / ``nova-studio-mark.png`` / ``nova-studio.ico``，
三者均登记在 ``resources/resources.qrc``，编译进 Qt 资源系统。

运行::

    python -m nova_book.studio.make_icons
    python src/nova_book/studio/make_icons.py
"""
from __future__ import annotations

import io
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QBuffer, QByteArray
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

STUDIO_DIR = Path(__file__).resolve().parent
ICONS_DIR = STUDIO_DIR.parent / "resources" / "icons"

SVG_FULL = ICONS_DIR / "nova-studio.svg"
SVG_MARK = ICONS_DIR / "nova-studio-mark.svg"
PNG_FULL = ICONS_DIR / "nova-studio.png"
PNG_MARK = ICONS_DIR / "nova-studio-mark.png"
ICO = ICONS_DIR / "nova-studio.ico"


def render(svg_path: Path, size: int) -> QImage:
    renderer = QSvgRenderer(str(svg_path))
    if not renderer.isValid():
        raise RuntimeError(f"SVG 无效：{svg_path}")
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(QColor(0, 0, 0, 0))
    painter = QPainter(img)
    renderer.render(painter)
    painter.end()
    return img


def png_bytes(img: QImage) -> bytes:
    buf = QBuffer()
    buf.open(QBuffer.WriteOnly)
    if not img.save(buf, "PNG"):
        raise RuntimeError("PNG 编码失败")
    buf.close()
    return bytes(QByteArray(buf.data()))


def main() -> int:
    for p in (SVG_FULL, SVG_MARK):
        if not p.is_file():
            raise FileNotFoundError(f"缺少矢量源：{p}")

    full = render(SVG_FULL, 256)
    mark = render(SVG_MARK, 256)
    if not full.save(str(PNG_FULL), "PNG"):
        raise RuntimeError(f"PNG 写入失败：{PNG_FULL}")
    if not mark.save(str(PNG_MARK), "PNG"):
        raise RuntimeError(f"PNG 写入失败：{PNG_MARK}")

    # Windows 应用图标：多尺寸 ICO（Vista+ 支持 PNG-in-ICO），Pillow 合成。
    im = Image.open(io.BytesIO(png_bytes(mark))).convert("RGBA")
    im.save(
        str(ICO), format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )

    for p in (PNG_FULL, PNG_MARK, ICO):
        print(f"OK {p.name} {p.stat().st_size} B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
