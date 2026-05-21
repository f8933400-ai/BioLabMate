"""About page."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QScrollArea, QVBoxLayout, QWidget

from src.i18n import normalize_language, tr
from src.version import APP_DISPLAY_NAME


class AboutWidget(QWidget):
    def __init__(self, language: str | None = None) -> None:
        super().__init__()
        self.language = normalize_language(language)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setAlignment(Qt.AlignTop)

        self.title = QLabel(APP_DISPLAY_NAME)
        self.title.setStyleSheet("font-size: 24px; font-weight: 700; color: #0f766e;")
        content_layout.addWidget(self.title)

        self.body = QLabel()
        self.body.setWordWrap(True)
        self.body.setAlignment(Qt.AlignTop)
        self.body.setStyleSheet("font-size: 15px; line-height: 1.45;")
        content_layout.addWidget(self.body)
        content_layout.addStretch(1)

        scroll.setWidget(content)
        layout.addWidget(scroll)
        self.set_language(self.language)

    def set_language(self, language: str) -> None:
        self.language = normalize_language(language)
        self.body.setText(tr("about.body", self.language))
