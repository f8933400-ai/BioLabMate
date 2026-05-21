"""BioLabMate application entry point."""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from src.ui.app_style import configure_application_font
from src.ui.main_window import MainWindow
from src.utils import APP_NAME


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    configure_application_font()
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
