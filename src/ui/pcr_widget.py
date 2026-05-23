"""PCR master mix calculator page."""

from __future__ import annotations

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDateEdit,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.calculations.pcr import PCRCalculationError, calculate_pcr_master_mix, pcr_result_rows
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_experiment_to_excel
from src.i18n import normalize_language, tr
from src.utils import resource_path, timestamp_for_filename


class PCRWidget(QWidget):
    experiment_type = "PCR Master Mix"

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

        calculators = QHBoxLayout()
        calculators.addWidget(self._build_reaction_group())
        calculators.addWidget(self._build_component_group())
        layout.addLayout(calculators)

        self.result_group = QGroupBox()
        result_layout = QVBoxLayout(self.result_group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        result_layout.addWidget(self.result_box)

        buttons = QHBoxLayout()
        self.calculate_button = QPushButton()
        self.calculate_button.clicked.connect(self.calculate)
        self.demo_button = QPushButton()
        self.demo_button.clicked.connect(self.load_demo_csv)
        self.save_button = QPushButton()
        self.save_button.clicked.connect(self.save_record)
        self.export_button = QPushButton()
        self.export_button.clicked.connect(self.export_excel)
        buttons.addWidget(self.calculate_button)
        buttons.addWidget(self.demo_button)
        buttons.addWidget(self.save_button)
        buttons.addWidget(self.export_button)
        buttons.addStretch(1)
        result_layout.addLayout(buttons)

        layout.addWidget(self.result_group, stretch=1)
        self.set_language(self.language)

    def _build_metadata_group(self) -> QGroupBox:
        self.metadata_group = QGroupBox()
        grid = QGridLayout(self.metadata_group)
        self.experiment_name = QLineEdit("PCR Master Mix Practice")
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

    def _build_reaction_group(self) -> QGroupBox:
        self.reaction_group = QGroupBox()
        form = QFormLayout(self.reaction_group)
        self.sample_count = QLineEdit("8")
        self.replicates = QLineEdit("2")
        self.reaction_volume = QLineEdit("25")
        self.overage_percent = QLineEdit("10")
        self.sample_count_label = QLabel()
        self.replicates_label = QLabel()
        self.reaction_volume_label = QLabel()
        self.overage_percent_label = QLabel()
        form.addRow(self.sample_count_label, self.sample_count)
        form.addRow(self.replicates_label, self.replicates)
        form.addRow(self.reaction_volume_label, self.reaction_volume)
        form.addRow(self.overage_percent_label, self.overage_percent)
        return self.reaction_group

    def _build_component_group(self) -> QGroupBox:
        self.component_group = QGroupBox()
        form = QFormLayout(self.component_group)
        self.buffer = QLineEdit("5")
        self.dntp = QLineEdit("0.5")
        self.forward_primer = QLineEdit("0.5")
        self.reverse_primer = QLineEdit("0.5")
        self.polymerase = QLineEdit("0.25")
        self.template = QLineEdit("1")
        self.buffer_label = QLabel()
        self.dntp_label = QLabel()
        self.forward_primer_label = QLabel()
        self.reverse_primer_label = QLabel()
        self.polymerase_label = QLabel()
        self.template_label = QLabel()
        form.addRow(self.buffer_label, self.buffer)
        form.addRow(self.dntp_label, self.dntp)
        form.addRow(self.forward_primer_label, self.forward_primer)
        form.addRow(self.reverse_primer_label, self.reverse_primer)
        form.addRow(self.polymerase_label, self.polymerase)
        form.addRow(self.template_label, self.template)
        return self.component_group

    def set_language(self, language: str) -> None:
        self.language = normalize_language(language)
        self.title.setText(tr("pcr.title", self.language))
        self.metadata_group.setTitle(tr("pcr.experiment_info", self.language))
        self.experiment_name_label.setText(tr("pcr.experiment_name", self.language))
        self.date_label.setText(tr("pcr.date", self.language))
        self.operator_label.setText(tr("pcr.operator", self.language))
        self.notes_label.setText(tr("pcr.notes", self.language))
        self.reaction_group.setTitle(tr("pcr.reaction_group", self.language))
        self.sample_count_label.setText(tr("pcr.sample_count", self.language))
        self.replicates_label.setText(tr("pcr.replicates", self.language))
        self.reaction_volume_label.setText(tr("pcr.reaction_volume", self.language))
        self.overage_percent_label.setText(tr("pcr.overage_percent", self.language))
        self.component_group.setTitle(tr("pcr.component_group", self.language))
        self.buffer_label.setText(tr("pcr.component.buffer", self.language))
        self.dntp_label.setText(tr("pcr.component.dntp", self.language))
        self.forward_primer_label.setText(tr("pcr.component.forward_primer", self.language))
        self.reverse_primer_label.setText(tr("pcr.component.reverse_primer", self.language))
        self.polymerase_label.setText(tr("pcr.component.polymerase", self.language))
        self.template_label.setText(tr("pcr.component.template", self.language))
        self.result_group.setTitle(tr("pcr.results", self.language))
        self.calculate_button.setText(tr("pcr.calculate", self.language))
        self.demo_button.setText(tr("pcr.import_demo_csv", self.language))
        self.save_button.setText(tr("pcr.save_history", self.language))
        self.export_button.setText(tr("pcr.export_excel", self.language))
        if self.result_data:
            self._refresh_result_text()

    def _experiment_info(self) -> dict[str, object]:
        return {
            "experiment_name": self.experiment_name.text().strip() or "Untitled Experiment",
            "date": self.date.date().toString("yyyy-MM-dd"),
            "operator": self.operator.text().strip() or "Student",
            "experiment_type": self.experiment_type,
        }

    def _read_float(self, text: str, field_key: str) -> float:
        field_name = tr(field_key, self.language)
        try:
            return float(str(text).strip())
        except ValueError as exc:
            raise ValueError(tr("pcr.error.invalid_number", self.language).format(field=field_name)) from exc

    def _read_inputs(self) -> dict[str, object]:
        component_volumes = {
            "buffer": self._read_float(self.buffer.text(), "pcr.component.buffer"),
            "dntp": self._read_float(self.dntp.text(), "pcr.component.dntp"),
            "forward_primer": self._read_float(self.forward_primer.text(), "pcr.component.forward_primer"),
            "reverse_primer": self._read_float(self.reverse_primer.text(), "pcr.component.reverse_primer"),
            "polymerase": self._read_float(self.polymerase.text(), "pcr.component.polymerase"),
            "template": self._read_float(self.template.text(), "pcr.component.template"),
        }
        return {
            "sample_count": self._read_float(self.sample_count.text(), "pcr.sample_count"),
            "replicates": self._read_float(self.replicates.text(), "pcr.replicates"),
            "reaction_volume_ul": self._read_float(self.reaction_volume.text(), "pcr.reaction_volume"),
            "overage_percent": self._read_float(self.overage_percent.text(), "pcr.overage_percent"),
            "component_volumes_ul": component_volumes,
        }

    def calculate(self) -> None:
        try:
            inputs = self._read_inputs()
            result = calculate_pcr_master_mix(
                sample_count=inputs["sample_count"],
                replicates=inputs["replicates"],
                reaction_volume_ul=inputs["reaction_volume_ul"],
                overage_percent=inputs["overage_percent"],
                component_volumes_ul=inputs["component_volumes_ul"],
            )
        except (ValueError, PCRCalculationError) as exc:
            self._show_error(self._translate_error(str(exc)))
            return

        self.input_data = [
            {
                "sample_count": result.sample_count,
                "replicates": result.replicates,
                "reaction_count": result.reaction_count,
                "reaction_volume_ul": result.reaction_volume_ul,
                "overage_percent": result.overage_percent,
                **{f"{key}_ul": value for key, value in result.per_reaction_volumes.items() if key != "water"},
            }
        ]
        self.result_data = pcr_result_rows(result)
        self.result_summary = tr("pcr.result.summary", self.language).format(
            reactions=result.reaction_count,
            overage=result.overage_percent,
            total=result.total_volume_ul,
        )
        self._refresh_result_text()

    def _refresh_result_text(self) -> None:
        if not self.input_data or not self.result_data:
            return
        inputs = self.input_data[0]
        effective_reaction_count = float(inputs["reaction_count"]) * (1 + float(inputs["overage_percent"]) / 100)
        total_row = next((row for row in self.result_data if row["component"] == "total"), None)
        total_volume = total_row["total_ul"] if total_row else 0
        self.result_summary = tr("pcr.result.summary", self.language).format(
            reactions=inputs["reaction_count"],
            overage=inputs["overage_percent"],
            total=total_volume,
        )
        lines = [
            tr("pcr.result.heading", self.language),
            tr("pcr.result.sample_count", self.language).format(value=inputs["sample_count"]),
            tr("pcr.result.replicates", self.language).format(value=inputs["replicates"]),
            tr("pcr.result.reaction_count", self.language).format(value=inputs["reaction_count"]),
            tr("pcr.result.overage", self.language).format(value=float(inputs["overage_percent"])),
            tr("pcr.result.effective_reaction_count", self.language).format(value=effective_reaction_count),
            "",
            tr("pcr.result.table_heading", self.language),
        ]
        for row in self.result_data:
            lines.append(
                tr("pcr.result.component_line", self.language).format(
                    component=self._component_label(str(row["component"])),
                    per_reaction=row["per_reaction_ul"],
                    total=row["total_ul"],
                )
            )
        self.result_box.setPlainText("\n".join(lines))

    def _component_label(self, component: str) -> str:
        component_keys = {
            "buffer": "pcr.component.buffer",
            "dntp": "pcr.component.dntp",
            "forward_primer": "pcr.component.forward_primer",
            "reverse_primer": "pcr.component.reverse_primer",
            "polymerase": "pcr.component.polymerase",
            "template": "pcr.component.template",
            "water": "pcr.component.water",
            "total": "pcr.component.total",
        }
        if component in component_keys:
            return tr(component_keys[component], self.language)
        return component

    def _translate_error(self, message: str) -> str:
        direct_messages = {
            "Water volume is negative. Component volumes exceed reaction volume.": "pcr.error.water_negative",
        }
        if message in direct_messages:
            return tr(direct_messages[message], self.language)

        field_keys = {
            "Sample count": "pcr.sample_count",
            "Replicates": "pcr.replicates",
            "Reaction volume": "pcr.reaction_volume",
            "Overage percent": "pcr.overage_percent",
            "Buffer volume": "pcr.component.buffer",
            "dNTP volume": "pcr.component.dntp",
            "Forward primer volume": "pcr.component.forward_primer",
            "Reverse primer volume": "pcr.component.reverse_primer",
            "Polymerase volume": "pcr.component.polymerase",
            "Template volume": "pcr.component.template",
        }
        for english_field, field_key in field_keys.items():
            field_name = tr(field_key, self.language)
            if message == f"{english_field} must be a positive integer.":
                return tr("pcr.error.positive_integer", self.language).format(field=field_name)
            if message == f"{english_field} must be a positive number.":
                return tr("pcr.error.positive_number", self.language).format(field=field_name)
            if message == f"{english_field} must be non-negative.":
                return tr("pcr.error.non_negative", self.language).format(field=field_name)
        return message

    def load_demo_csv(self) -> None:
        try:
            import pandas as pd

            frame = pd.read_csv(resource_path("demo_data/pcr_demo.csv"))
            values = dict(zip(frame["parameter"], frame["value"], strict=True))
        except Exception as exc:  # noqa: BLE001
            self._show_error(tr("pcr.error.demo_load_failed", self.language).format(error=exc))
            return

        mapping = {
            "sample_count": self.sample_count,
            "replicates": self.replicates,
            "reaction_volume_ul": self.reaction_volume,
            "overage_percent": self.overage_percent,
            "buffer_ul": self.buffer,
            "dntp_ul": self.dntp,
            "forward_primer_ul": self.forward_primer,
            "reverse_primer_ul": self.reverse_primer,
            "polymerase_ul": self.polymerase,
            "template_ul": self.template,
        }
        for key, widget in mapping.items():
            if key in values:
                widget.setText(str(values[key]))

    def save_record(self) -> None:
        if not self.result_data:
            self._show_error(tr("pcr.error.calculate_before_save", self.language))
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
            tr("pcr.saved_title", self.language),
            tr("pcr.saved_message", self.language),
        )

    def export_excel(self) -> None:
        if not self.result_data:
            self._show_error(tr("pcr.error.calculate_before_export", self.language))
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_pcr_master_mix.xlsx"
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("pcr.export_dialog_title", self.language),
            default_name,
            "Excel Workbook (*.xlsx)",
        )
        if not path:
            return
        try:
            export_experiment_to_excel(path, self._experiment_info(), self.input_data, self.result_data, self.notes.toPlainText())
        except Exception as exc:  # noqa: BLE001
            self._show_error(tr("pcr.error.export_failed", self.language).format(error=exc))
            return
        QMessageBox.information(
            self,
            tr("pcr.export_done_title", self.language),
            tr("pcr.export_done_message", self.language).format(path=path),
        )

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, tr("pcr.error_title", self.language), message)
