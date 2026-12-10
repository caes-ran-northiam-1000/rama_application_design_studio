"""Render the source SVG into the standard macOS iconset PNG sizes."""
from __future__ import annotations

import argparse
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer


ICON_SIZES = {
    "icon_16x16.png": 16,
    "icon_16x16@2x.png": 32,
    "icon_32x32.png": 32,
    "icon_32x32@2x.png": 64,
    "icon_128x128.png": 128,
    "icon_128x128@2x.png": 256,
    "icon_256x256.png": 256,
    "icon_256x256@2x.png": 512,
    "icon_512x512.png": 512,
    "icon_512x512@2x.png": 1024,
}


def render_iconset(destination: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    source = root / "assets" / "brand" / "app_icon.svg"
    renderer = QSvgRenderer(str(source))
    if not renderer.isValid():
        raise RuntimeError(f"Could not read the app icon artwork: {source}")

    destination.mkdir(parents=True, exist_ok=True)
    for filename, size in ICON_SIZES.items():
        image = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        renderer.render(painter)
        painter.end()
        output = destination / filename
        if not image.save(str(output), "PNG"):
            raise RuntimeError(f"Could not write app icon image: {output}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="Output .iconset directory")
    args = parser.parse_args()
    QGuiApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps)
    app = QGuiApplication([])
    render_iconset(args.destination)
    app.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
