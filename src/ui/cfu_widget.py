"""CFU calculator page."""

from __future__ import annotations

from dataclasses import asdict

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDateEdit,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.calculations.cfu import CFUCalculationError, calculate_plate_results, summarize_by_sample
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_experiment_to_excel
from src.i18n import normalize_language, tr
from src.utils import resource_path, timestamp_for_filename


class CFUWidget(QWidget):
    experiment_type = "CFU"

    def __init__(self, database: DatabaseManager, language: str | None = None) -> None:
        super().__init__()
        self.database = database
        self.language = normalize_language(language)
        self.input_data: list[dict[str, object]] = []
        self.result_data: list[dict[str, object]] = []
        self.result_summary = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        self.title = QLabel()
        self.title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(self.title)

        layout.addWidget(self._build_metadata_group())
        layout.addWidget(self._build_input_group(), stretch=2)
        layout.addWidget(self._build_result_group(), stretch=1)
        self.set_language(self.language)

    def _build_metadata_group(self) -> QGroupBox:
        self.metadata_group = QGroupBox()
        grid = QGridLayout(self.metadata_group)
        self.experiment_name = QLineEdit("CFU Practice")
        self.operator = QLineEdit("Student")
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.notes = QTextEdit()
        self.notes.setFixedHeight(58)
        self.experiment_name_label = QLabel()
        self.date_label = QLabel()
        self.operator_label = QLabel()
        self.notes_label = QLabel()
        grid.addWidget(self.experiment_name_label, 0, 0)
        grid.addWidget(self.experiment_name, 0, 1)
        grid.addWidget(self.date_label, 0, 2)
        grid.addWidget(self.date, 0, 3)
        grid.addWidget(self.operator_label, 1, 0)
        grid.addWidget(self.operator, 1, 1)
        grid.addWidget(self.notes_label, 1, 2)
        grid.addWidget(self.notes, 1, 3)
        return self.metadata_group

    def _build_input_group(self) -> QGroupBox:
        self.input_group = QGroupBox()
        layout = QVBoxLayout(self.input_group)
        self.table = QTableWidget(0, 4)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.table)

        buttons = QHBoxLayout()
        self.add_button = QPushButton()
        self.add_button.clicked.connect(lambda: self.add_row())
        self.remove_button = QPushButton()
        self.remove_button.clicked.connect(self.remove_selected_rows)
        self.demo_button = QPushButton()
        self.demo_button.clicked.connect(self.load_demo_csv)
        self.calculate_button = QPushButton()
        self.calculate_button.clicked.connect(self.calculate)
        buttons.addWidget(self.add_button)
        buttons.addWidget(self.remove_button)
        buttons.addWidget(self.demo_button)
        buttons.addWidget(self.calculate_button)
        buttons.addStretch(1)
        layout.addLayout(buttons)

        self.add_row({"sample_id": "S1", "dilution_factor": 100000, "plated_volume_ml": 0.1, "colonies": 52})
        self.add_row({"sample_id": "S1", "dilution_factor": 100000, "plated_volume_ml": 0.1, "colonies": 48})
        return self.input_group

    def _build_result_group(self) -> QGroupBox:
        self.result_group = QGroupBox()
        layout = QVBoxLayout(self.result_group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        layout.addWidget(self.result_box)

        buttons = QHBoxLayout()
        self.save_button = QPushButton()
        self.save_button.clicked.connect(self.save_record)
        self.export_excel_button = QPushButton()
        self.export_excel_button.clicked.connect(self.export_excel)
        self.export_csv_button = QPushButton()
        self.export_csv_button.clicked.connect(self.export_result_csv)
        buttons.addWidget(self.save_button)
        buttons.addWidget(self.export_excel_button)
        buttons.addWidget(self.export_csv_button)
        buttons.addStretch(1)
        layout.addLayout(buttons)
        return self.result_group

    def set_language(self, language: str) -> None:
        self.language = normalize_language(language)
        self.title.setText(tr("cfu.title", self.language))
        self.metadata_group.setTitle(tr("cfu.experiment_info", self.language))
        self.experiment_name_label.setText(tr("cfu.experiment_name", self.language))
        self.date_label.setText(tr("cfu.date", self.language))
        self.operator_label.setText(tr("cfu.operator", self.language))
        self.notes_label.setText(tr("cfu.notes", self.language))
        self.input_group.setTitle(tr("cfu.plate_data", self.language))
        self._refresh_table_headers()
        self.add_button.setText(tr("cfu.add_row", self.language))
        self.remove_button.setText(tr("cfu.remove_selected", self.language))
        self.demo_button.setText(tr("cfu.import_demo_csv", self.language))
        self.calculate_button.setText(tr("cfu.calculate", self.language))
        self.result_group.setTitle(tr("cfu.results", self.language))
        self.save_button.setText(tr("cfu.save_history", self.language))
        self.export_excel_button.setText(tr("cfu.export_excel", self.language))
        self.export_csv_button.setText(tr("cfu.export_csv", self.language))
        if self.result_data:
            self._refresh_result_text()

    def _refresh_table_headers(self) -> None:
        self.table.setHorizontalHeaderLabels(
            [
                tr("cfu.table.sample_id", self.language),
                tr("cfu.table.dilution_factor", self.language),
                tr("cfu.table.plated_volume_ml", self.language),
                tr("cfu.table.colonies", self.language),
            ]
        )

    def add_row(self, values: dict[str, object] | None = None) -> None:
        values = values or {"sample_id": "", "dilution_factor": "", "plated_volume_ml": "", "colonies": ""}
        row = self.table.rowCount()
        self.table.insertRow(row)
        columns = ["sample_id", "dilution_factor", "plated_volume_ml", "colonies"]
        for column, key in enumerate(columns):
            self.table.setItem(row, column, QTableWidgetItem(str(values.get(key, ""))))

    def remove_selected_rows(self) -> None:
        selected_rows = sorted({index.row() for index in self.table.selectedIndexes()}, reverse=True)
        for row in selected_rows:
            self.table.removeRow(row)

    def _records_from_table(self) -> list[dict[str, object]]:
        records: list[dict[str, object]] = []
        for row in range(self.table.rowCount()):
            values = [
                self.table.item(row, column).text().strip() if self.table.item(row, column) else ""
                for column in range(4)
            ]
            if not any(values):
                continue
            sample_id, dilution, volume, colonies = values
            try:
                records.append(
                    {
                        "sample_id": sample_id or f"Sample {row + 1}",
                        "dilution_factor": float(dilution),
                        "plated_volume_ml": float(volume),
                        "colonies": colonies,
                    }
                )
            except ValueError as exc:
                raise CFUCalculationError(
                    tr("cfu.error.row_invalid_number", self.language).format(row=row + 1)
                ) from exc
        if not records:
            raise CFUCalculationError(tr("cfu.error.no_rows", self.language))
        return records

    def load_demo_csv(self) -> None:
        try:
            import pandas as pd

            demo_path = resource_path("demo_data/cfu_demo.csv")
            frame = pd.read_csv(demo_path)
            records = frame.to_dict(orient="records")
        except Exception as exc:  # noqa: BLE001 - GUI should show friendly errors.
            self._show_error(tr("cfu.error.demo_load_failed", self.language).format(error=exc))
            return
        self.table.setRowCount(0)
        for record in records:
            self.add_row(record)

    def calculate(self) -> None:
        try:
            records = self._records_from_table()
            plate_results = calculate_plate_results(records)
            summaries = summarize_by_sample(plate_results)
        except CFUCalculationError as exc:
            self._show_error(self._translate_error(str(exc)))
            return

        self.input_data = records
        self.result_data = []
        for result in plate_results:
            row = asdict(result)
            row["section"] = "Plate Result"
            self.result_data.append(row)

        for summary in summaries:
            row = asdict(summary)
            row["section"] = "Summary"
            self.result_data.append(row)

        first_summary = summaries[0]
        self.result_summary = tr("cfu.result.summary", self.language).format(
            count=len(summaries),
            mean=first_summary.mean_cfu_per_ml,
        )
        self._refresh_result_text()

    def _refresh_result_text(self) -> None:
        summary_rows = [row for row in self.result_data if row.get("section") == "Summary"]
        if summary_rows:
            self.result_summary = tr("cfu.result.summary", self.language).format(
                count=len(summary_rows),
                mean=summary_rows[0]["mean_cfu_per_ml"],
            )

        lines = [tr("cfu.result.plate_heading", self.language)]
        for row in self.result_data:
            if row.get("section") != "Plate Result":
                continue
            lines.append(
                tr("cfu.result.plate_line", self.language).format(
                    sample_id=row["sample_id"],
                    colonies=row["colonies"],
                    cfu=row["cfu_per_ml"],
                    warning=self._translate_warning(str(row["warning"])),
                )
            )

        lines.append("")
        lines.append(tr("cfu.result.summary_heading", self.language))
        for row in self.result_data:
            if row.get("section") != "Summary":
                continue
            lines.append(
                tr("cfu.result.summary_line", self.language).format(
                    sample_id=row["sample_id"],
                    plate_count=row["plate_count"],
                    mean=row["mean_cfu_per_ml"],
                    sd=row["sd_cfu_per_ml"],
                    cv=row["cv_percent"],
                )
            )
        self.result_box.setPlainText("\n".join(lines))

    def _translate_warning(self, message: str) -> str:
        warning_keys = {
            "OK": "cfu.warning.ok",
            "Warning: colony count is below the common countable range (<30).": "cfu.warning.low_count",
            "Warning: colony count is above the common countable range (>300).": "cfu.warning.high_count",
        }
        if message in warning_keys:
            return tr(warning_keys[message], self.language)
        return message

    def _translate_error(self, message: str) -> str:
        direct_messages = {
            "Colony count must be an integer.": "cfu.error.colonies_integer",
            "Colony count must be finite.": "cfu.error.colonies_finite",
            "Colony count cannot be negative.": "cfu.error.colonies_non_negative",
            "At least one CFU value is required.": "cfu.error.no_cfu_values",
            "CFU values must be finite and non-negative.": "cfu.error.cfu_values_valid",
        }
        if message in direct_messages:
            return tr(direct_messages[message], self.language)

        field_keys = {
            "Dilution factor": "cfu.table.dilution_factor",
            "Plated volume": "cfu.table.plated_volume_ml",
        }
        for english_field, field_key in field_keys.items():
            field_name = tr(field_key, self.language)
            if message == f"{english_field} must be a number.":
                return tr("cfu.error.invalid_number", self.language).format(field=field_name)
            if message == f"{english_field} must be greater than 0.":
                return tr("cfu.error.positive", self.language).format(field=field_name)
        return message

    def _experiment_info(self) -> dict[str, object]:
        return {
            "experiment_name": self.experiment_name.text().strip() or "Untitled Experiment",
            "date": self.date.date().toString("yyyy-MM-dd"),
            "operator": self.operator.text().strip() or "Student",
            "experiment_type": self.experiment_type,
        }

    def save_record(self) -> None:
        if not self.result_data:
            self._show_error(tr("cfu.error.calculate_before_save", self.language))
            return
        info = self._experiment_info()
        self.database.add_experiment(
            ExperimentRecord(
                experiment_name=str(info["experiment_name"]),
                date=str(info["date"]),
                operator=str(info["operator"]),
                experiment_type=self.experiment_type,
                result_summary=self.result_summary,
                notes=self.notes.toPlainText(),
                input_data_json=to_json(self.input_data),
                result_data_json=to_json(self.result_data),
            )
        )
        QMessageBox.information(
            self,
            tr("cfu.saved_title", self.language),
            tr("cfu.saved_message", self.language),
        )

    def export_excel(self) -> None:
        if not self.result_data:
            self._show_error(tr("cfu.error.calculate_before_export_excel", self.language))
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_cfu.xlsx"
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("cfu.export_excel_dialog_title", self.language),
            default_name,
            "Excel Workbook (*.xlsx)",
        )
        if not path:
            return
        try:
            export_experiment_to_excel(path, self._experiment_info(), self.input_data, self.result_data, self.notes.toPlainText())
        except Exception as exc:  # noqa: BLE001
            self._show_error(tr("cfu.error.export_failed", self.language).format(error=exc))
            return
        QMessageBox.information(
            self,
            tr("cfu.export_done_title", self.language),
            tr("cfu.export_excel_done_message", self.language).format(path=path),
        )

    def export_result_csv(self) -> None:
        if not self.result_data:
            self._show_error(tr("cfu.error.calculate_before_export_csv", self.language))
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_cfu_results.csv"
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("cfu.export_csv_dialog_title", self.language),
            default_name,
            "CSV (*.csv)",
        )
        if not path:
            return
        try:
            import pandas as pd

            pd.DataFrame(self.result_data).to_csv(path, index=False)
        except Exception as exc:  # noqa: BLE001
            self._show_error(tr("cfu.error.export_failed", self.language).format(error=exc))
            return
        QMessageBox.information(
            self,
            tr("cfu.export_done_title", self.language),
            tr("cfu.export_csv_done_message", self.language).format(path=path),
        )

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, tr("cfu.error_title", self.language), message)
