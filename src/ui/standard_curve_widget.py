"""Standard curve analyzer page."""

from __future__ import annotations

from datetime import datetime
from shutil import copyfile

from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QPixmap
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
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.calculations.standard_curve import (
    StandardCurveError,
    generate_standard_curve_plot,
    linear_regression,
    predict_unknowns,
)
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_experiment_to_excel
from src.i18n import normalize_language, tr
from src.utils import ensure_directory, get_user_data_dir, resource_path, timestamp_for_filename


class StandardCurveWidget(QWidget):
    experiment_type = "Standard Curve"

    def __init__(self, database: DatabaseManager, language: str | None = None) -> None:
        super().__init__()
        self.database = database
        self.language = normalize_language(language)
        self.input_data: list[dict[str, object]] = []
        self.result_data: list[dict[str, object]] = []
        self.result_summary = ""
        self.chart_path = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        self.title = QLabel()
        self.title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(self.title)

        layout.addWidget(self._build_metadata_group())

        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(self._build_input_group())
        splitter.addWidget(self._build_result_group())
        splitter.setSizes([560, 520])
        layout.addWidget(splitter, stretch=1)
        self.set_language(self.language)

    def _build_metadata_group(self) -> QGroupBox:
        self.metadata_group = QGroupBox()
        grid = QGridLayout(self.metadata_group)
        self.experiment_name = QLineEdit("Standard Curve Practice")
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

    def _build_input_group(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 8, 0)

        self.standards_group = QGroupBox()
        standards_layout = QVBoxLayout(self.standards_group)
        self.standard_table = QTableWidget(0, 2)
        self.standard_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.standard_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        standards_layout.addWidget(self.standard_table)
        standard_buttons = QHBoxLayout()
        self.add_standard_button = QPushButton()
        self.add_standard_button.clicked.connect(lambda: self.add_standard_row())
        self.remove_standard_button = QPushButton()
        self.remove_standard_button.clicked.connect(lambda: self.remove_selected_rows(self.standard_table))
        standard_buttons.addWidget(self.add_standard_button)
        standard_buttons.addWidget(self.remove_standard_button)
        standard_buttons.addStretch(1)
        standards_layout.addLayout(standard_buttons)

        self.unknown_group = QGroupBox()
        unknown_layout = QVBoxLayout(self.unknown_group)
        self.unknown_table = QTableWidget(0, 2)
        self.unknown_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.unknown_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        unknown_layout.addWidget(self.unknown_table)
        unknown_buttons = QHBoxLayout()
        self.add_unknown_button = QPushButton()
        self.add_unknown_button.clicked.connect(lambda: self.add_unknown_row())
        self.remove_unknown_button = QPushButton()
        self.remove_unknown_button.clicked.connect(lambda: self.remove_selected_rows(self.unknown_table))
        self.demo_button = QPushButton()
        self.demo_button.clicked.connect(self.load_demo_csv)
        self.calculate_button = QPushButton()
        self.calculate_button.clicked.connect(self.calculate)
        unknown_buttons.addWidget(self.add_unknown_button)
        unknown_buttons.addWidget(self.remove_unknown_button)
        unknown_buttons.addWidget(self.demo_button)
        unknown_buttons.addWidget(self.calculate_button)
        unknown_buttons.addStretch(1)
        unknown_layout.addLayout(unknown_buttons)

        layout.addWidget(self.standards_group, stretch=1)
        layout.addWidget(self.unknown_group, stretch=1)

        for concentration, absorbance in [(0, 0.05), (1, 0.18), (2, 0.31), (4, 0.58), (8, 1.1)]:
            self.add_standard_row({"concentration": concentration, "absorbance": absorbance})
        self.add_unknown_row({"sample_id": "U1", "absorbance": 0.45})
        return container

    def _build_result_group(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(8, 0, 0, 0)

        self.result_group = QGroupBox()
        result_layout = QVBoxLayout(self.result_group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        result_layout.addWidget(self.result_box)

        self.chart_label = QLabel()
        self.chart_label.setAlignment(Qt.AlignCenter)
        self.chart_label.setMinimumHeight(260)
        self.chart_label.setStyleSheet("background: white; border: 1px solid #cfd9d6; border-radius: 6px;")
        result_layout.addWidget(self.chart_label)

        buttons = QHBoxLayout()
        self.save_button = QPushButton()
        self.save_button.clicked.connect(self.save_record)
        self.export_excel_button = QPushButton()
        self.export_excel_button.clicked.connect(self.export_excel)
        self.export_chart_button = QPushButton()
        self.export_chart_button.clicked.connect(self.export_chart)
        buttons.addWidget(self.save_button)
        buttons.addWidget(self.export_excel_button)
        buttons.addWidget(self.export_chart_button)
        buttons.addStretch(1)
        result_layout.addLayout(buttons)

        layout.addWidget(self.result_group)
        return container

    def set_language(self, language: str) -> None:
        self.language = normalize_language(language)
        self.title.setText(tr("standard.title", self.language))
        self.metadata_group.setTitle(tr("standard.experiment_info", self.language))
        self.experiment_name_label.setText(tr("standard.experiment_name", self.language))
        self.date_label.setText(tr("standard.date", self.language))
        self.operator_label.setText(tr("standard.operator", self.language))
        self.notes_label.setText(tr("standard.notes", self.language))
        self.standards_group.setTitle(tr("standard.standards_group", self.language))
        self.unknown_group.setTitle(tr("standard.unknowns_group", self.language))
        self._refresh_table_headers()
        self.add_standard_button.setText(tr("standard.add_standard", self.language))
        self.remove_standard_button.setText(tr("standard.remove_selected", self.language))
        self.add_unknown_button.setText(tr("standard.add_unknown", self.language))
        self.remove_unknown_button.setText(tr("standard.remove_selected", self.language))
        self.demo_button.setText(tr("standard.import_demo_csv", self.language))
        self.calculate_button.setText(tr("standard.calculate", self.language))
        self.result_group.setTitle(tr("standard.results", self.language))
        self.save_button.setText(tr("standard.save_history", self.language))
        self.export_excel_button.setText(tr("standard.export_excel", self.language))
        self.export_chart_button.setText(tr("standard.export_chart", self.language))
        if self.result_data:
            self._refresh_result_text()
        elif not self.chart_path:
            self.chart_label.setText(tr("standard.chart_placeholder", self.language))

    def _refresh_table_headers(self) -> None:
        self.standard_table.setHorizontalHeaderLabels(
            [
                tr("standard.table.concentration", self.language),
                tr("standard.table.absorbance", self.language),
            ]
        )
        self.unknown_table.setHorizontalHeaderLabels(
            [
                tr("standard.table.sample_id", self.language),
                tr("standard.table.absorbance", self.language),
            ]
        )

    def add_standard_row(self, values: dict[str, object] | None = None) -> None:
        values = values or {"concentration": "", "absorbance": ""}
        row = self.standard_table.rowCount()
        self.standard_table.insertRow(row)
        self.standard_table.setItem(row, 0, QTableWidgetItem(str(values.get("concentration", ""))))
        self.standard_table.setItem(row, 1, QTableWidgetItem(str(values.get("absorbance", ""))))

    def add_unknown_row(self, values: dict[str, object] | None = None) -> None:
        values = values or {"sample_id": "", "absorbance": ""}
        row = self.unknown_table.rowCount()
        self.unknown_table.insertRow(row)
        self.unknown_table.setItem(row, 0, QTableWidgetItem(str(values.get("sample_id", ""))))
        self.unknown_table.setItem(row, 1, QTableWidgetItem(str(values.get("absorbance", ""))))

    def remove_selected_rows(self, table: QTableWidget) -> None:
        selected_rows = sorted({index.row() for index in table.selectedIndexes()}, reverse=True)
        for row in selected_rows:
            table.removeRow(row)

    def load_demo_csv(self) -> None:
        try:
            import pandas as pd

            frame = pd.read_csv(resource_path("demo_data/standard_curve_demo.csv"))
            standards = frame[frame["type"] == "standard"]
            unknowns = frame[frame["type"] == "unknown"]
        except Exception as exc:  # noqa: BLE001
            self._show_error(tr("standard.error.demo_load_failed", self.language).format(error=exc))
            return

        self.standard_table.setRowCount(0)
        for _, row in standards.iterrows():
            self.add_standard_row({"concentration": row["concentration"], "absorbance": row["absorbance"]})
        self.unknown_table.setRowCount(0)
        for _, row in unknowns.iterrows():
            self.add_unknown_row({"sample_id": row["sample_id"], "absorbance": row["absorbance"]})

    def _read_standards(self) -> list[dict[str, float]]:
        rows: list[dict[str, float]] = []
        for row in range(self.standard_table.rowCount()):
            concentration_text = self.standard_table.item(row, 0).text().strip() if self.standard_table.item(row, 0) else ""
            absorbance_text = self.standard_table.item(row, 1).text().strip() if self.standard_table.item(row, 1) else ""
            if not concentration_text and not absorbance_text:
                continue
            try:
                rows.append({"concentration": float(concentration_text), "absorbance": float(absorbance_text)})
            except ValueError as exc:
                raise StandardCurveError(
                    tr("standard.error.standard_row_invalid", self.language).format(row=row + 1)
                ) from exc
        if len(rows) < 2:
            raise StandardCurveError(tr("standard.error.need_two_standards", self.language))
        return rows

    def _read_unknowns(self) -> list[dict[str, object]]:
        rows: list[dict[str, object]] = []
        for row in range(self.unknown_table.rowCount()):
            sample_id = self.unknown_table.item(row, 0).text().strip() if self.unknown_table.item(row, 0) else ""
            absorbance_text = self.unknown_table.item(row, 1).text().strip() if self.unknown_table.item(row, 1) else ""
            if not sample_id and not absorbance_text:
                continue
            try:
                rows.append({"sample_id": sample_id or f"Unknown {row + 1}", "absorbance": float(absorbance_text)})
            except ValueError as exc:
                raise StandardCurveError(
                    tr("standard.error.unknown_row_invalid", self.language).format(row=row + 1)
                ) from exc
        return rows

    def calculate(self) -> None:
        try:
            standard_rows = self._read_standards()
            unknown_rows = self._read_unknowns()
            concentrations = [row["concentration"] for row in standard_rows]
            absorbances = [row["absorbance"] for row in standard_rows]
            regression = linear_regression(concentrations, absorbances)
            predictions = predict_unknowns(unknown_rows, regression, concentrations)
            plot_dir = ensure_directory(get_user_data_dir() / "plots")
            filename = "standard_curve_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".png"
            self.chart_path = generate_standard_curve_plot(
                concentrations,
                absorbances,
                regression,
                plot_dir / filename,
                predictions,
            )
        except (ValueError, StandardCurveError) as exc:
            self._show_error(self._translate_error(str(exc)))
            return

        self.input_data = [{"section": "standard", **row} for row in standard_rows]
        self.input_data.extend({"section": "unknown", **row} for row in unknown_rows)
        self.result_data = [
            {
                "section": "Regression",
                "slope": regression.slope,
                "intercept": regression.intercept,
                "r_squared": regression.r_squared,
                "n_points": regression.n_points,
                "warning": regression.warning,
            }
        ]
        self.result_data.extend({"section": "Unknown Prediction", **row} for row in predictions)

        self.result_summary = tr("standard.result.summary", self.language).format(
            slope=regression.slope,
            r_squared=regression.r_squared,
        )
        self._refresh_result_text()
        self._show_chart()

    def _refresh_result_text(self) -> None:
        regression_rows = [row for row in self.result_data if row.get("section") == "Regression"]
        if not regression_rows:
            return
        regression = regression_rows[0]
        self.result_summary = tr("standard.result.summary", self.language).format(
            slope=regression["slope"],
            r_squared=regression["r_squared"],
        )
        lines = [
            tr("standard.result.regression_heading", self.language),
            tr("standard.result.slope_line", self.language).format(slope=regression["slope"]),
            tr("standard.result.intercept_line", self.language).format(intercept=regression["intercept"]),
            tr("standard.result.r_squared_line", self.language).format(r_squared=regression["r_squared"]),
        ]
        warning = str(regression.get("warning", ""))
        if warning:
            lines.append(self._translate_warning(warning))

        prediction_rows = [row for row in self.result_data if row.get("section") == "Unknown Prediction"]
        lines.extend(["", tr("standard.result.unknown_heading", self.language)])
        if prediction_rows:
            for row in prediction_rows:
                lines.append(
                    tr("standard.result.unknown_line", self.language).format(
                        sample_id=row["sample_id"],
                        absorbance=row["absorbance"],
                        concentration=row["predicted_concentration"],
                        status=self._translate_status(str(row["status"])),
                    )
                )
                if row.get("warning"):
                    lines.append(f"  {self._translate_warning(str(row['warning']))}")
        else:
            lines.append(tr("standard.result.no_unknowns", self.language))
        self.result_box.setPlainText("\n".join(lines))

    def _translate_status(self, status: str) -> str:
        status_keys = {
            "Not checked": "standard.status.not_checked",
            "In range": "standard.status.in_range",
            "Out of standard range": "standard.status.out_of_range",
        }
        if status in status_keys:
            return tr(status_keys[status], self.language)
        return status

    def _translate_warning(self, message: str) -> str:
        if message == "Warning: R² is below 0.98; review standard points and fit quality.":
            return tr("standard.warning.low_r_squared", self.language)
        prefix = "Predicted concentration is outside the standard range ("
        suffix = ")."
        if message.startswith(prefix) and message.endswith(suffix):
            range_text = message[len(prefix) : -len(suffix)]
            return tr("standard.warning.out_of_range", self.language).format(range=range_text)
        return message

    def _translate_error(self, message: str) -> str:
        direct_messages = {
            "Concentration and absorbance lists must have the same length.": "standard.error.length_mismatch",
            "At least two standard points are required.": "standard.error.need_two_standards",
            "Standard concentrations must not all be identical.": "standard.error.identical_concentrations",
            "Slope cannot be zero when predicting concentration.": "standard.error.zero_slope",
        }
        if message in direct_messages:
            return tr(direct_messages[message], self.language)

        field_keys = {
            "Concentrations": "standard.table.concentration",
            "Standard concentrations": "standard.table.concentration",
            "Absorbances": "standard.table.absorbance",
            "Absorbance": "standard.table.absorbance",
            "Unknown absorbance": "standard.table.absorbance",
            "Slope": "standard.field.slope",
            "Intercept": "standard.field.intercept",
        }
        for english_field, field_key in field_keys.items():
            field_name = tr(field_key, self.language)
            if message == f"{english_field} contains a non-numeric value.":
                return tr("standard.error.contains_non_numeric", self.language).format(field=field_name)
            if message == f"{english_field} contains a non-finite value.":
                return tr("standard.error.contains_non_finite", self.language).format(field=field_name)
            if message == f"{english_field} must be numeric.":
                return tr("standard.error.must_be_numeric", self.language).format(field=field_name)
            if message == f"{english_field} must be finite.":
                return tr("standard.error.must_be_finite", self.language).format(field=field_name)
        return message

    def _show_chart(self) -> None:
        if not self.chart_path:
            return
        pixmap = QPixmap(str(self.chart_path))
        if pixmap.isNull():
            self.chart_label.setText(tr("standard.chart_failed", self.language))
            return
        scaled = pixmap.scaled(self.chart_label.width(), 300, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.chart_label.setPixmap(scaled)

    def _experiment_info(self) -> dict[str, object]:
        return {
            "experiment_name": self.experiment_name.text().strip() or "Untitled Experiment",
            "date": self.date.date().toString("yyyy-MM-dd"),
            "operator": self.operator.text().strip() or "Student",
            "experiment_type": self.experiment_type,
        }

    def save_record(self) -> None:
        if not self.result_data:
            self._show_error(tr("standard.error.calculate_before_save", self.language))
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
                chart_path=str(self.chart_path) if self.chart_path else None,
            )
        )
        QMessageBox.information(
            self,
            tr("standard.saved_title", self.language),
            tr("standard.saved_message", self.language),
        )

    def export_excel(self) -> None:
        if not self.result_data:
            self._show_error(tr("standard.error.calculate_before_export_excel", self.language))
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_standard_curve.xlsx"
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("standard.export_excel_dialog_title", self.language),
            default_name,
            "Excel Workbook (*.xlsx)",
        )
        if not path:
            return
        try:
            export_experiment_to_excel(
                path,
                self._experiment_info(),
                self.input_data,
                self.result_data,
                self.notes.toPlainText(),
                self.chart_path,
            )
        except Exception as exc:  # noqa: BLE001
            self._show_error(tr("standard.error.export_failed", self.language).format(error=exc))
            return
        QMessageBox.information(
            self,
            tr("standard.export_done_title", self.language),
            tr("standard.export_excel_done_message", self.language).format(path=path),
        )

    def export_chart(self) -> None:
        if not self.chart_path:
            self._show_error(tr("standard.error.calculate_before_export_chart", self.language))
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_standard_curve.png"
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("standard.export_chart_dialog_title", self.language),
            default_name,
            "PNG Image (*.png)",
        )
        if not path:
            return
        try:
            copyfile(self.chart_path, path)
        except OSError as exc:
            self._show_error(tr("standard.error.export_failed", self.language).format(error=exc))
            return
        QMessageBox.information(
            self,
            tr("standard.export_done_title", self.language),
            tr("standard.export_chart_done_message", self.language).format(path=path),
        )

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, tr("standard.error_title", self.language), message)
