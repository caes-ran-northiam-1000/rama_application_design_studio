"""Application entry point."""
import sys

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from .config import APP_NAME
from .ui.main_window import Studio


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName("Rama ADB Studio")
    app.setFont(QFont(".AppleSystemUIFont", 13))
    window = Studio()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

