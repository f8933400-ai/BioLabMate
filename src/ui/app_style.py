"""Shared desktop application styling helpers."""

from __future__ import annotations

import sys

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication


def configure_application_font() -> None:
    """Apply a concrete application font to avoid Qt fallback warnings."""

    app = QApplication.instance()
    if app is None:
        return
    family = "Microsoft YaHei" if sys.platform.startswith("win") else "Arial"
    app.setFont(QFont(family, 10))
