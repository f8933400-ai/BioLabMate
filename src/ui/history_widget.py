"""Experiment history page."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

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
from src.i18n import normalize_language, tr
from src.utils import timestamp_for_filename


ALL_FILTER = "__all__"


def _experiment_info_from_record(record) -> dict[str, object]:
    return {
        "experiment_name": record["experiment_name"],
        "date": record["date"],
        "operator": record["operator"],
        "experiment_type": record["experiment_type"],
        "result_summary": record["result_summary"],
        "created_at": record["created_at"],
    }


def export_history_record_to_excel(
    database: DatabaseManager,
    record_id: int,
    output_path: str | Path,
) -> Path:
    """Re-export a saved history record to a BioLabMate Excel workbook."""

    record = database.get_experiment(record_id)
    if record is None:
        raise ValueError("History record was not found.")
    return export_experiment_to_excel(
        output_path,
        _experiment_info_from_record(record),
        from_json(record["input_data_json"]),
        from_json(record["result_data_json"]),
        record["notes"] or "",
        record["chart_path"] or record["attachment_path"] or None,
    )


def _format_scalar(value: Any) -> str:
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def _format_rows(data: Any, language: str) -> str:
    if data in (None, "", []):
        return tr("history.detail.no_data", language)
    if isinstance(data, dict):
        return "\n".join(f"- {key}: {_format_scalar(value)}" for key, value in data.items())
    if isinstance(data, list):
        lines: list[str] = []
        for index, row in enumerate(data, start=1):
            if isinstance(row, dict):
                values = "; ".join(f"{key}: {_format_scalar(value)}" for key, value in row.items())
                lines.append(f"{index}. {values}")
            else:
                lines.append(f"{index}. {_format_scalar(row)}")
        return "\n".join(lines) if lines else tr("history.detail.no_data", language)
    return _format_scalar(data)


def format_history_detail(record, language: str | None = "en") -> str:
    """Build a readable detail view for a history record."""

    language = normalize_language(language)
    info = _experiment_info_from_record(record)
    input_data = from_json(record["input_data_json"])
    result_data = from_json(record["result_data_json"])
    notes = record["notes"] or tr("history.detail.no_notes", language)
    chart_path = record["chart_path"] or tr("history.detail.none", language)
    attachment_path = record["attachment_path"] or tr("history.detail.none", language)

    sections = [
        tr("history.detail.experiment_info", language),
        _format_rows(info, language),
        "",
        tr("history.detail.input_data", language),
        _format_rows(input_data, language),
        "",
        tr("history.detail.calculation_result", language),
        _format_rows(result_data, language),
        "",
        tr("history.detail.notes", language),
        notes,
        "",
        tr("history.detail.attachments", language),
        f"- chart_path: {chart_path}\n- attachment_path: {attachment_path}",
    ]
    return "\n".join(sections)


class HistoryWidget(QWidget):
    def __init__(self, database: DatabaseManager, language: str | None = None) -> None:
        super().__init__()
        self.database = database
        self.language = normalize_language(language)
        self.current_record_id: int | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        self.title = QLabel()
        self.title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(self.title)

        toolbar = QHBoxLayout()
        self.filter_label = QLabel()
        toolbar.addWidget(self.filter_label)
        self.filter_combo = QComboBox()
        self.filter_combo.currentIndexChanged.connect(self.refresh_records)
        toolbar.addWidget(self.filter_combo)
        self.refresh_button = QPushButton()
        self.refresh_button.clicked.connect(self.refresh_records)
        toolbar.addWidget(self.refresh_button)
        self.export_button = QPushButton()
        self.export_button.clicked.connect(self.export_selected_record)
        toolbar.addWidget(self.export_button)
        toolbar.addStretch(1)
        layout.addLayout(toolbar)

        splitter = QSplitter(Qt.Vertical)
        self.table = QTableWidget(0, 7)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.itemSelectionChanged.connect(self.show_selected_record)
        splitter.addWidget(self.table)

        self.detail_box = QPlainTextEdit()
        self.detail_box.setReadOnly(True)
        splitter.addWidget(self.detail_box)
        splitter.setSizes([440, 220])
        layout.addWidget(splitter, stretch=1)

        self.set_language(self.language, refresh_detail=False)
        self.refresh_records()

    def set_language(self, language: str, refresh_detail: bool = True) -> None:
        self.language = normalize_language(language)
        self.title.setText(tr("history.title", self.language))
        self.filter_label.setText(tr("history.filter_label", self.language))
        self.refresh_button.setText(tr("history.refresh", self.language))
        self.export_button.setText(tr("history.reexport_excel", self.language))
        self.detail_box.setPlaceholderText(tr("history.detail_placeholder", self.language))
        self._configure_table_headers()
        self._populate_filter_combo(self._selected_filter_value())
        if refresh_detail:
            self._refresh_current_detail()

    def _configure_table_headers(self) -> None:
        self.table.setHorizontalHeaderLabels(
            [
                tr("history.table.id", self.language),
                tr("history.table.experiment_name", self.language),
                tr("history.table.date", self.language),
                tr("history.table.operator", self.language),
                tr("history.table.type", self.language),
                tr("history.table.result_summary", self.language),
                tr("history.table.notes", self.language),
            ]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    def _selected_filter_value(self) -> str:
        data = self.filter_combo.currentData()
        if data in (None, ""):
            return ALL_FILTER
        return str(data)

    def _populate_filter_combo(self, current_filter: str | None = None) -> None:
        selected_filter = current_filter or ALL_FILTER
        self.filter_combo.blockSignals(True)
        self.filter_combo.clear()
        self.filter_combo.addItem(tr("history.filter_all", self.language), ALL_FILTER)
        for experiment_type in self.database.experiment_types():
            self.filter_combo.addItem(experiment_type, experiment_type)
        index = self.filter_combo.findData(selected_filter)
        self.filter_combo.setCurrentIndex(index if index >= 0 else 0)
        self.filter_combo.blockSignals(False)

    def refresh_records(self, *_args) -> None:
        current_filter = self._selected_filter_value()
        selected_record_id = self.current_record_id
        self._populate_filter_combo(current_filter)

        selected_type = None if self._selected_filter_value() == ALL_FILTER else self._selected_filter_value()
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
            row_to_select = 0
            if selected_record_id is not None:
                for row_index, row in enumerate(rows):
                    if int(row["id"]) == selected_record_id:
                        row_to_select = row_index
                        break
            self.table.selectRow(row_to_select)
            self.current_record_id = int(rows[row_to_select]["id"])
            self._show_record_detail(rows[row_to_select])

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
            self.detail_box.setPlainText(tr("history.error.record_not_found", self.language))
            return
        self._show_record_detail(record)

    def _show_record_detail(self, record) -> None:
        self.detail_box.setPlainText(format_history_detail(record, self.language))

    def _refresh_current_detail(self) -> None:
        if self.current_record_id is None:
            return
        record = self.database.get_experiment(self.current_record_id)
        if record is None:
            self.detail_box.setPlainText(tr("history.error.record_not_found", self.language))
            return
        self._show_record_detail(record)

    def export_selected_record(self) -> None:
        if self.current_record_id is None:
            QMessageBox.warning(
                self,
                tr("history.select_record_title", self.language),
                tr("history.select_record_message", self.language),
            )
            return
        record = self.database.get_experiment(self.current_record_id)
        if record is None:
            QMessageBox.warning(
                self,
                tr("history.export_unavailable_title", self.language),
                tr("history.error.record_not_found", self.language),
            )
            return

        default_name = timestamp_for_filename(record["experiment_name"]) + "_history_export.xlsx"
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("history.export_dialog_title", self.language),
            default_name,
            "Excel Workbook (*.xlsx)",
        )
        if not path:
            return
        try:
            export_history_record_to_excel(self.database, int(record["id"]), path)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.warning(
                self,
                tr("history.export_failed_title", self.language),
                tr("history.export_failed_message", self.language).format(error=exc),
            )
            return
        QMessageBox.information(
            self,
            tr("history.export_done_title", self.language),
            tr("history.export_done_message", self.language).format(path=path),
        )

    def _experiment_info_from_record(self, record) -> dict[str, object]:
        return _experiment_info_from_record(record)
