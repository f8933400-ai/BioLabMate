"""Main BioLabMate window."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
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
from src.ui.about_widget import AboutWidget
from src.ui.app_style import configure_application_font
from src.ui.cfu_widget import CFUWidget
from src.ui.colony_counter_widget import ColonyCounterWidget
from src.ui.dilution_widget import DilutionWidget
from src.ui.history_widget import HistoryWidget
from src.ui.plate_map_widget import PlateMapWidget
from src.ui.pcr_widget import PCRWidget
from src.ui.standard_curve_widget import StandardCurveWidget
from src.utils import APP_NAME


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        configure_application_font()
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1180, 760)
        self.setMinimumSize(900, 600)
        self.database = DatabaseManager()

        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        header = QLabel(APP_NAME)
        header.setObjectName("AppHeader")
        header.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        header.setFixedHeight(58)
        root_layout.addWidget(header)

        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        self.navigation = QListWidget()
        self.navigation.setObjectName("Navigation")
        self.navigation.setFixedWidth(230)
        for label in [
            "配液与稀释",
            "微生物 CFU",
            "标准曲线",
            "PCR Master Mix",
            "Plate / Lane Map",
            "Colony Counter",
            "实验历史",
            "About",
        ]:
            item = QListWidgetItem(label)
            item.setTextAlignment(Qt.AlignVCenter)
            self.navigation.addItem(item)

        divider = QFrame()
        divider.setFrameShape(QFrame.VLine)
        divider.setObjectName("Divider")

        self.stack = QStackedWidget()
        self.stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.stack.addWidget(self._scrollable_page(DilutionWidget(self.database)))
        self.stack.addWidget(self._scrollable_page(CFUWidget(self.database)))
        self.stack.addWidget(self._scrollable_page(StandardCurveWidget(self.database)))
        self.stack.addWidget(self._scrollable_page(PCRWidget(self.database)))
        self.stack.addWidget(self._scrollable_page(PlateMapWidget(self.database)))
        self.stack.addWidget(self._scrollable_page(ColonyCounterWidget(self.database)))
        self.stack.addWidget(self._scrollable_page(HistoryWidget(self.database)))
        self.stack.addWidget(self._scrollable_page(AboutWidget()))

        body_layout.addWidget(self.navigation)
        body_layout.addWidget(divider)
        body_layout.addWidget(self.stack, stretch=1)
        root_layout.addWidget(body, stretch=1)

        self.setCentralWidget(root)
        self.navigation.currentRowChanged.connect(self._change_page)
        self.navigation.setCurrentRow(0)
        self.setStyleSheet(self._stylesheet())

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

    def _change_page(self, row: int) -> None:
        self.stack.setCurrentIndex(row)
        current = self.stack.currentWidget()
        if isinstance(current, QScrollArea):
            current = current.widget()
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
        #AppHeader {
            background: #0f766e;
            color: white;
            font-size: 24px;
            font-weight: 700;
            padding-left: 24px;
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
