"""Experiment history page."""

from __future__ import annotations

import json

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.database import DatabaseManager, from_json
from src.export_excel import export_experiment_to_excel
from src.utils import timestamp_for_filename


class HistoryWidget(QWidget):
    def __init__(self, database: DatabaseManager) -> None:
        super().__init__()
        self.database = database
        self.current_record_id: int | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        title = QLabel("实验历史")
        title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(title)

        toolbar = QHBoxLayout()
        toolbar.addWidget(QLabel("实验类型"))
        self.filter_combo = QComboBox()
        self.filter_combo.currentTextChanged.connect(self.refresh_records)
        toolbar.addWidget(self.filter_combo)
        refresh_button = QPushButton("刷新")
        refresh_button.clicked.connect(self.refresh_records)
        toolbar.addWidget(refresh_button)
        export_button = QPushButton("从历史重新导出 Excel")
        export_button.clicked.connect(self.export_selected_record)
        toolbar.addWidget(export_button)
        toolbar.addStretch(1)
        layout.addLayout(toolbar)

        splitter = QSplitter(Qt.Vertical)
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["ID", "实验名称", "日期", "操作者", "类型", "结果摘要", "备注"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.itemSelectionChanged.connect(self.show_selected_record)
        splitter.addWidget(self.table)

        self.detail_box = QPlainTextEdit()
        self.detail_box.setReadOnly(True)
        self.detail_box.setPlaceholderText("选中一条历史记录后，这里会显示完整输入、计算结果和附件路径。")
        splitter.addWidget(self.detail_box)
        splitter.setSizes([440, 220])
        layout.addWidget(splitter, stretch=1)

        self.refresh_records()

    def refresh_records(self, *_args) -> None:
        current = self.filter_combo.currentText() or "All"
        self.filter_combo.blockSignals(True)
        self.filter_combo.clear()
        self.filter_combo.addItem("All")
        for experiment_type in self.database.experiment_types():
            self.filter_combo.addItem(experiment_type)
        index = self.filter_combo.findText(current)
        self.filter_combo.setCurrentIndex(index if index >= 0 else 0)
        self.filter_combo.blockSignals(False)

        selected_type = self.filter_combo.currentText()
        rows = self.database.list_experiments(selected_type)
        self.current_record_id = None
        self.detail_box.clear()
        self.table.setRowCount(len(rows))
        for row_index, row in enumerate(rows):
            values = [
                row["id"],
                row["experiment_name"],
                row["date"],
                row["operator"],
                row["experiment_type"],
                row["result_summary"],
                row["notes"],
            ]
            for column_index, value in enumerate(values):
                self.table.setItem(row_index, column_index, QTableWidgetItem(str(value or "")))
        if rows:
            self.table.selectRow(0)

    def show_selected_record(self) -> None:
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            self.current_record_id = None
            self.detail_box.clear()
            return

        record_id_item = self.table.item(selected_rows[0].row(), 0)
        if record_id_item is None:
            return
        self.current_record_id = int(record_id_item.text())
        record = self.database.get_experiment(self.current_record_id)
        if record is None:
            self.detail_box.setPlainText("未找到选中的历史记录。")
            return

        detail = {
            "experiment_info": self._experiment_info_from_record(record),
            "input_data": from_json(record["input_data_json"]),
            "calculation_result": from_json(record["result_data_json"]),
            "notes": record["notes"] or "",
            "chart_path": record["chart_path"] or "",
            "attachment_path": record["attachment_path"] or "",
        }
        self.detail_box.setPlainText(json.dumps(detail, ensure_ascii=False, indent=2))

    def export_selected_record(self) -> None:
        if self.current_record_id is None:
            QMessageBox.warning(self, "请选择记录", "请先选中一条历史记录。")
            return
        record = self.database.get_experiment(self.current_record_id)
        if record is None:
            QMessageBox.warning(self, "无法导出", "未找到选中的历史记录。")
            return

        default_name = timestamp_for_filename(record["experiment_name"]) + "_history_export.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "从历史重新导出 Excel", default_name, "Excel Workbook (*.xlsx)")
        if not path:
            return
        try:
            export_experiment_to_excel(
                path,
                self._experiment_info_from_record(record),
                from_json(record["input_data_json"]),
                from_json(record["result_data_json"]),
                record["notes"] or "",
                record["chart_path"] or record["attachment_path"] or None,
            )
        except Exception as exc:  # noqa: BLE001
            QMessageBox.warning(self, "导出失败", f"导出失败：{exc}")
            return
        QMessageBox.information(self, "导出完成", f"Excel 已导出到：\n{path}")

    def _experiment_info_from_record(self, record) -> dict[str, object]:
        return {
            "experiment_name": record["experiment_name"],
            "date": record["date"],
            "operator": record["operator"],
            "experiment_type": record["experiment_type"],
            "result_summary": record["result_summary"],
            "created_at": record["created_at"],
        }
