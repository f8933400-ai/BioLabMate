"""Main BioLabMate window."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.database import DatabaseManager
from src.i18n import language_options, load_language, normalize_language, save_language, tr
from src.ui.about_widget import AboutWidget
from src.ui.app_style import configure_application_font
from src.ui.cfu_widget import CFUWidget
from src.ui.colony_counter_widget import ColonyCounterWidget
from src.ui.dilution_widget import DilutionWidget
from src.ui.history_widget import HistoryWidget
from src.ui.plate_map_widget import PlateMapWidget
from src.ui.pcr_widget import PCRWidget
from src.ui.primer_dna_widget import PrimerDNAWidget
from src.ui.standard_curve_widget import StandardCurveWidget
from src.utils import APP_NAME


NAVIGATION_KEYS = [
    "nav.dilution",
    "nav.cfu",
    "nav.standard_curve",
    "nav.pcr",
    "nav.primer_dna",
    "nav.plate_lane",
    "nav.colony_counter",
    "nav.history",
    "nav.about",
]


class MainWindow(QMainWindow):
    def __init__(self, language: str | None = None, persist_language: bool = True) -> None:
        configure_application_font()
        super().__init__()
        self.language = normalize_language(language or load_language())
        self.persist_language = persist_language
        self.setWindowTitle(APP_NAME)
        self.resize(1180, 760)
        self.setMinimumSize(900, 600)
        self.database = DatabaseManager()

        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        header = QWidget()
        header.setObjectName("AppHeaderBar")
        header.setFixedHeight(58)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 0, 24, 0)
        header_layout.setSpacing(12)
        self.header_title = QLabel(APP_NAME)
        self.header_title.setObjectName("AppHeader")
        self.header_title.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        header_layout.addWidget(self.header_title, stretch=1)
        self.language_label = QLabel()
        self.language_label.setObjectName("LanguageLabel")
        header_layout.addWidget(self.language_label)
        self.language_selector = QComboBox()
        self.language_selector.setObjectName("LanguageSelector")
        for code, label in language_options():
            self.language_selector.addItem(label, code)
        self._set_language_selector(self.language)
        self.language_selector.currentIndexChanged.connect(self._language_changed)
        header_layout.addWidget(self.language_selector)
        root_layout.addWidget(header)

        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        self.navigation = QListWidget()
        self.navigation.setObjectName("Navigation")
        self.navigation.setFixedWidth(230)
        for label in self._navigation_labels():
            item = QListWidgetItem(label)
            item.setTextAlignment(Qt.AlignVCenter)
            self.navigation.addItem(item)

        divider = QFrame()
        divider.setFrameShape(QFrame.VLine)
        divider.setObjectName("Divider")

        self.stack = QStackedWidget()
        self.stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.stack.addWidget(self._scrollable_page(DilutionWidget(self.database, self.language)))
        self.stack.addWidget(self._scrollable_page(CFUWidget(self.database, self.language)))
        self.stack.addWidget(self._scrollable_page(StandardCurveWidget(self.database, self.language)))
        self.stack.addWidget(self._scrollable_page(PCRWidget(self.database, self.language)))
        self.stack.addWidget(self._scrollable_page(PrimerDNAWidget(self.database, self.language)))
        self.stack.addWidget(self._scrollable_page(PlateMapWidget(self.database, self.language)))
        self.stack.addWidget(self._scrollable_page(ColonyCounterWidget(self.database, self.language)))
        self.stack.addWidget(self._scrollable_page(HistoryWidget(self.database, self.language)))
        self.stack.addWidget(self._scrollable_page(AboutWidget(self.language)))

        body_layout.addWidget(self.navigation)
        body_layout.addWidget(divider)
        body_layout.addWidget(self.stack, stretch=1)
        root_layout.addWidget(body, stretch=1)

        self.setCentralWidget(root)
        self.navigation.currentRowChanged.connect(self._change_page)
        self.navigation.setCurrentRow(0)
        self._apply_language()
        self.setStyleSheet(self._stylesheet())

    def _navigation_labels(self) -> list[str]:
        return [tr(key, self.language) for key in NAVIGATION_KEYS]

    def _set_language_selector(self, language: str) -> None:
        index = self.language_selector.findData(normalize_language(language))
        self.language_selector.blockSignals(True)
        self.language_selector.setCurrentIndex(index if index >= 0 else 0)
        self.language_selector.blockSignals(False)

    def _language_changed(self) -> None:
        language = self.language_selector.currentData()
        self.language = normalize_language(str(language))
        if self.persist_language:
            save_language(self.language)
        self._apply_language()

    def _apply_language(self) -> None:
        self.language_label.setText(tr("language.selector", self.language))
        for index, label in enumerate(self._navigation_labels()):
            item = self.navigation.item(index)
            if item is not None:
                item.setText(label)
        for index in range(self.stack.count()):
            widget = self._page_widget(index)
            set_language = getattr(widget, "set_language", None)
            if callable(set_language):
                set_language(self.language)

    def _scrollable_page(self, widget: QWidget) -> QScrollArea:
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.NoFrame)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        area.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        area.setMinimumSize(0, 0)
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        area.setWidget(widget)
        return area

    def _page_widget(self, index: int) -> QWidget | None:
        current = self.stack.widget(index)
        if isinstance(current, QScrollArea):
            return current.widget()
        return current

    def _change_page(self, row: int) -> None:
        self.stack.setCurrentIndex(row)
        current = self._page_widget(row)
        refresh = getattr(current, "refresh_records", None)
        if callable(refresh):
            refresh()

    def _stylesheet(self) -> str:
        font_family = 'Arial, "PingFang SC", "Helvetica Neue"'
        if sys.platform.startswith("win"):
            font_family = '"Microsoft YaHei", Arial'

        stylesheet = """
        QMainWindow, QWidget {
            background: #f7faf9;
            color: #172026;
            font-family: __FONT_FAMILY__;
            font-size: 13px;
        }
        #AppHeaderBar {
            background: #0f766e;
        }
        #AppHeader {
            background: #0f766e;
            color: white;
            font-size: 24px;
            font-weight: 700;
        }
        #LanguageLabel {
            background: #0f766e;
            color: white;
            font-weight: 600;
        }
        #LanguageSelector {
            min-width: 112px;
        }
        #Navigation {
            background: #ecf5f2;
            border: none;
            padding: 14px 10px;
            font-size: 14px;
        }
        #Navigation::item {
            min-height: 42px;
            padding-left: 14px;
            border-radius: 6px;
            margin: 4px 0;
        }
        #Navigation::item:selected {
            background: #0f766e;
            color: white;
        }
        #Divider {
            color: #d5e3df;
        }
        QGroupBox {
            border: 1px solid #d5e3df;
            border-radius: 6px;
            margin-top: 12px;
            padding: 14px 12px 12px 12px;
            font-weight: 600;
            background: #ffffff;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 4px;
        }
        QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox, QTableWidget {
            background: white;
            border: 1px solid #cfd9d6;
            border-radius: 5px;
            padding: 5px;
        }
        QTableWidget {
            gridline-color: #dbe6e2;
        }
        QPushButton {
            background: #0f766e;
            color: white;
            border: none;
            border-radius: 5px;
            padding: 8px 12px;
            font-weight: 600;
        }
        QPushButton:hover {
            background: #115e59;
        }
        QPushButton:disabled {
            background: #aab7b3;
        }
        """
        return stylesheet.replace("__FONT_FAMILY__", font_family)
