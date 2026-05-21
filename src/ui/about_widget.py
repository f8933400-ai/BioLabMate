"""About page."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QScrollArea, QVBoxLayout, QWidget

from src.version import APP_DISPLAY_NAME


class AboutWidget(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setAlignment(Qt.AlignTop)

        title = QLabel(APP_DISPLAY_NAME)
        title.setStyleSheet("font-size: 24px; font-weight: 700; color: #0f766e;")
        content_layout.addWidget(title)

        body = QLabel(
            "BioLabMate 是一个面向本科生物实验课程的本地桌面工具箱，"
            "用于练习常见湿实验计算、数据整理、实验记录保存和 Excel 报告导出。\n\n"
            "项目边界声明：\n"
            "• 本项目仅用于学习和作品集展示。\n"
            "• demo 数据均为模拟数据。\n"
            "• 本项目不替代正式实验室 SOP、GMP 系统、LIMS 系统或授权实验复核。\n"
            "• 所有计算结果都需要人工检查。\n\n"
            "目标平台：Windows 与 macOS，本地运行，不依赖云服务。"
        )
        body.setWordWrap(True)
        body.setAlignment(Qt.AlignTop)
        body.setStyleSheet("font-size: 15px; line-height: 1.45;")
        content_layout.addWidget(body)
        content_layout.addStretch(1)

        scroll.setWidget(content)
        layout.addWidget(scroll)
