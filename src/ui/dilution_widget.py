"""Dilution calculator page."""

from __future__ import annotations

import math

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QComboBox,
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

from src.calculations.dilution import (
    CalculationError,
    calculate_c1v1,
    calculate_mass_from_molarity,
    calculate_molarity_from_mass,
    calculate_molecular_weight,
    calculate_serial_dilution,
)
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_experiment_to_excel
from src.i18n import normalize_language, tr
from src.utils import timestamp_for_filename


CONVERSION_MODES = ("mass", "molarity", "molecular_weight")


CALCULATION_FIELD_KEYS = {
    "Stock concentration": "dilution.stock_concentration",
    "Target concentration": "dilution.target_concentration",
    "Final volume": "dilution.final_volume",
    "Molarity": "dilution.molarity",
    "Molecular weight": "dilution.molecular_weight",
    "Volume": "dilution.volume",
    "Mass": "dilution.mass",
    "Start concentration": "dilution.start_concentration",
    "Dilution factor": "dilution.dilution_factor",
    "Steps": "dilution.steps",
}


class DilutionWidget(QWidget):
    experiment_type = "Dilution"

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

        self.metadata_group = QGroupBox()
        metadata_layout = QGridLayout(self.metadata_group)
        self.experiment_name = QLineEdit("Dilution Practice")
        self.operator = QLineEdit("Student")
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.notes = QTextEdit()
        self.notes.setFixedHeight(58)
        self.experiment_name_label = QLabel()
        self.date_label = QLabel()
        self.operator_label = QLabel()
        self.notes_label = QLabel()
        metadata_layout.addWidget(self.experiment_name_label, 0, 0)
        metadata_layout.addWidget(self.experiment_name, 0, 1)
        metadata_layout.addWidget(self.date_label, 0, 2)
        metadata_layout.addWidget(self.date, 0, 3)
        metadata_layout.addWidget(self.operator_label, 1, 0)
        metadata_layout.addWidget(self.operator, 1, 1)
        metadata_layout.addWidget(self.notes_label, 1, 2)
        metadata_layout.addWidget(self.notes, 1, 3)
        layout.addWidget(self.metadata_group)

        calculators = QHBoxLayout()
        calculators.addWidget(self._build_c1v1_group())
        calculators.addWidget(self._build_conversion_group())
        calculators.addWidget(self._build_serial_group())
        layout.addLayout(calculators)

        self.result_group = QGroupBox()
        result_layout = QVBoxLayout(self.result_group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        result_layout.addWidget(self.result_box)
        button_layout = QHBoxLayout()
        self.save_button = QPushButton()
        self.save_button.clicked.connect(self.save_record)
        self.export_button = QPushButton()
        self.export_button.clicked.connect(self.export_excel)
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.export_button)
        button_layout.addStretch(1)
        result_layout.addLayout(button_layout)
        layout.addWidget(self.result_group, stretch=1)
        self.set_language(self.language)

    def _build_c1v1_group(self) -> QGroupBox:
        self.c1v1_group = QGroupBox()
        form = QFormLayout(self.c1v1_group)
        self.stock_conc = QLineEdit("100")
        self.target_conc = QLineEdit("10")
        self.final_volume = QLineEdit("50")
        self.stock_conc_label = QLabel()
        self.target_conc_label = QLabel()
        self.final_volume_label = QLabel()
        form.addRow(self.stock_conc_label, self.stock_conc)
        form.addRow(self.target_conc_label, self.target_conc)
        form.addRow(self.final_volume_label, self.final_volume)
        self.dilution_button = QPushButton()
        self.dilution_button.clicked.connect(self.calculate_dilution)
        form.addRow(self.dilution_button)
        return self.c1v1_group

    def _build_conversion_group(self) -> QGroupBox:
        self.conversion_group = QGroupBox()
        form = QFormLayout(self.conversion_group)
        self.mass_g = QLineEdit("0.5844")
        self.molarity_m = QLineEdit("0.1")
        self.molecular_weight = QLineEdit("58.44")
        self.volume_l = QLineEdit("0.1")
        self.conversion_mode = QComboBox()
        self.mass_label = QLabel()
        self.molarity_label = QLabel()
        self.molecular_weight_label = QLabel()
        self.volume_label = QLabel()
        self.conversion_mode_label = QLabel()
        form.addRow(self.mass_label, self.mass_g)
        form.addRow(self.molarity_label, self.molarity_m)
        form.addRow(self.molecular_weight_label, self.molecular_weight)
        form.addRow(self.volume_label, self.volume_l)
        form.addRow(self.conversion_mode_label, self.conversion_mode)
        self.conversion_button = QPushButton()
        self.conversion_button.clicked.connect(self.calculate_conversion)
        form.addRow(self.conversion_button)
        self._refresh_conversion_modes()
        return self.conversion_group

    def _build_serial_group(self) -> QGroupBox:
        self.serial_group = QGroupBox()
        form = QFormLayout(self.serial_group)
        self.serial_start = QLineEdit("100")
        self.serial_factor = QLineEdit("10")
        self.serial_steps = QLineEdit("5")
        self.serial_volume = QLineEdit("1")
        self.serial_start_label = QLabel()
        self.serial_factor_label = QLabel()
        self.serial_steps_label = QLabel()
        self.serial_volume_label = QLabel()
        form.addRow(self.serial_start_label, self.serial_start)
        form.addRow(self.serial_factor_label, self.serial_factor)
        form.addRow(self.serial_steps_label, self.serial_steps)
        form.addRow(self.serial_volume_label, self.serial_volume)
        self.serial_button = QPushButton()
        self.serial_button.clicked.connect(self.calculate_serial)
        form.addRow(self.serial_button)
        return self.serial_group

    def set_language(self, language: str) -> None:
        self.language = normalize_language(language)
        self.title.setText(tr("dilution.title", self.language))
        self.metadata_group.setTitle(tr("dilution.experiment_info", self.language))
        self.experiment_name_label.setText(tr("dilution.experiment_name", self.language))
        self.date_label.setText(tr("dilution.date", self.language))
        self.operator_label.setText(tr("dilution.operator", self.language))
        self.notes_label.setText(tr("dilution.notes", self.language))
        self.c1v1_group.setTitle(tr("dilution.c1v1_group", self.language))
        self.stock_conc_label.setText(tr("dilution.stock_concentration", self.language))
        self.target_conc_label.setText(tr("dilution.target_concentration", self.language))
        self.final_volume_label.setText(tr("dilution.final_volume", self.language))
        self.dilution_button.setText(tr("dilution.calculate_dilution", self.language))
        self.conversion_group.setTitle(tr("dilution.conversion_group", self.language))
        self.mass_label.setText(tr("dilution.mass_g", self.language))
        self.molarity_label.setText(tr("dilution.molarity_m", self.language))
        self.molecular_weight_label.setText(tr("dilution.molecular_weight_g_mol", self.language))
        self.volume_label.setText(tr("dilution.volume_l", self.language))
        self.conversion_mode_label.setText(tr("dilution.mode", self.language))
        self._refresh_conversion_modes()
        self.conversion_button.setText(tr("dilution.convert", self.language))
        self.serial_group.setTitle(tr("dilution.serial_group", self.language))
        self.serial_start_label.setText(tr("dilution.start_concentration", self.language))
        self.serial_factor_label.setText(tr("dilution.serial_dilution_factor", self.language))
        self.serial_steps_label.setText(tr("dilution.steps", self.language))
        self.serial_volume_label.setText(tr("dilution.tube_final_volume", self.language))
        self.serial_button.setText(tr("dilution.generate_gradient", self.language))
        self.result_group.setTitle(tr("dilution.results", self.language))
        self.save_button.setText(tr("dilution.save_history", self.language))
        self.export_button.setText(tr("dilution.export_excel", self.language))

    def _refresh_conversion_modes(self) -> None:
        current_mode = self.conversion_mode.currentData() or "mass"
        self.conversion_mode.blockSignals(True)
        self.conversion_mode.clear()
        for mode in CONVERSION_MODES:
            self.conversion_mode.addItem(tr(f"dilution.mode.{mode}", self.language), mode)
        index = self.conversion_mode.findData(current_mode)
        self.conversion_mode.setCurrentIndex(index if index >= 0 else 0)
        self.conversion_mode.blockSignals(False)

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
            value = float(str(text).strip())
        except ValueError as exc:
            raise ValueError(tr("dilution.error.invalid_number", self.language).format(field=field_name)) from exc
        if not math.isfinite(value):
            raise ValueError(tr("dilution.error.invalid_number", self.language).format(field=field_name))
        return value

    def _translate_error(self, message: str) -> str:
        direct_messages = {
            "Target concentration cannot exceed stock concentration for a dilution.": "dilution.error.target_exceeds_stock",
            "Calculated volumes are invalid. Please check the concentrations and final volume.": "dilution.error.invalid_calculated_volumes",
            "Dilution factor must be greater than 1 for serial dilution.": "dilution.error.factor_gt_one",
            "Calculated transfer or diluent volume is invalid.": "dilution.error.invalid_transfer",
        }
        if message in direct_messages:
            return tr(direct_messages[message], self.language)

        for english_field, field_key in CALCULATION_FIELD_KEYS.items():
            field_name = tr(field_key, self.language)
            if message == f"{english_field} must be greater than 0.":
                return tr("dilution.error.positive", self.language).format(field=field_name)
            if message == f"{english_field} cannot be negative.":
                return tr("dilution.error.non_negative", self.language).format(field=field_name)
            if message == f"{english_field} must be finite.":
                return tr("dilution.error.invalid_number", self.language).format(field=field_name)
            if message == f"{english_field} must be a positive integer.":
                return tr("dilution.error.positive_integer", self.language).format(field=field_name)
        return message

    def calculate_dilution(self) -> None:
        try:
            c1 = self._read_float(self.stock_conc.text(), "dilution.stock_concentration")
            c2 = self._read_float(self.target_conc.text(), "dilution.target_concentration")
            v2 = self._read_float(self.final_volume.text(), "dilution.final_volume")
            result = calculate_c1v1(c1, c2, v2)
        except (ValueError, CalculationError) as exc:
            self._show_error(self._translate_error(str(exc)))
            return

        self.input_data = [{"section": "C1V1", "stock_concentration": c1, "target_concentration": c2, "final_volume": v2}]
        self.result_data = [
            {
                "section": "C1V1",
                "stock_volume": result.stock_volume,
                "diluent_volume": result.diluent_volume,
                "final_volume": result.final_volume,
            }
        ]
        self.result_summary = tr("dilution.result.summary", self.language).format(
            stock=result.stock_volume,
            diluent=result.diluent_volume,
        )
        self.result_box.setPlainText(
            tr("dilution.result.process", self.language).format(
                c1=c1,
                c2=c2,
                v2=v2,
                v1=result.stock_volume,
                diluent=result.diluent_volume,
            )
        )

    def calculate_conversion(self) -> None:
        try:
            mode = str(self.conversion_mode.currentData() or "mass")
            mass = self._read_float(self.mass_g.text(), "dilution.mass")
            molarity = self._read_float(self.molarity_m.text(), "dilution.molarity")
            molecular_weight = self._read_float(self.molecular_weight.text(), "dilution.molecular_weight")
            volume = self._read_float(self.volume_l.text(), "dilution.volume")

            if mode == "mass":
                value = calculate_mass_from_molarity(molarity, molecular_weight, volume)
                result_text = tr("dilution.result.mass", self.language).format(value=value)
                result_key = "mass_g"
            elif mode == "molarity":
                value = calculate_molarity_from_mass(mass, molecular_weight, volume)
                result_text = tr("dilution.result.molarity", self.language).format(value=value)
                result_key = "molarity_m"
            else:
                value = calculate_molecular_weight(mass, molarity, volume)
                result_text = tr("dilution.result.molecular_weight", self.language).format(value=value)
                result_key = "molecular_weight_g_mol"
        except (ValueError, CalculationError) as exc:
            self._show_error(self._translate_error(str(exc)))
            return

        self.input_data = [
            {
                "section": "Mass-Molarity Conversion",
                "mass_g": mass,
                "molarity_m": molarity,
                "molecular_weight_g_mol": molecular_weight,
                "volume_l": volume,
                "mode": mode,
            }
        ]
        self.result_data = [{"section": "Mass-Molarity Conversion", result_key: value}]
        self.result_summary = result_text
        self.result_box.setPlainText(result_text)

    def calculate_serial(self) -> None:
        try:
            start = self._read_float(self.serial_start.text(), "dilution.start_concentration")
            factor = self._read_float(self.serial_factor.text(), "dilution.dilution_factor")
            steps = self._read_float(self.serial_steps.text(), "dilution.steps")
            volume = self._read_float(self.serial_volume.text(), "dilution.tube_final_volume")
            rows = calculate_serial_dilution(start, factor, steps, volume)
        except (ValueError, CalculationError) as exc:
            self._show_error(self._translate_error(str(exc)))
            return

        self.input_data = [
            {
                "section": "Serial Dilution",
                "start_concentration": start,
                "dilution_factor": factor,
                "steps": int(steps),
                "final_volume": volume,
            }
        ]
        self.result_data = rows
        lines = [tr("dilution.result.serial_heading", self.language)]
        for row in rows:
            lines.append(tr("dilution.result.serial_step", self.language).format(**row))
        self.result_summary = tr("dilution.result.serial_summary", self.language).format(
            steps=int(steps),
            concentration=rows[-1]["concentration"],
        )
        self.result_box.setPlainText("\n".join(lines))

    def save_record(self) -> None:
        if not self.result_data:
            self._show_error(tr("dilution.error.calculate_before_save", self.language))
            return
        info = self._experiment_info()
        record = ExperimentRecord(
            experiment_name=str(info["experiment_name"]),
            date=str(info["date"]),
            operator=str(info["operator"]),
            experiment_type=self.experiment_type,
            result_summary=self.result_summary,
            notes=self.notes.toPlainText(),
            input_data_json=to_json(self.input_data),
            result_data_json=to_json(self.result_data),
        )
        self.database.add_experiment(record)
        QMessageBox.information(
            self,
            tr("dilution.saved_title", self.language),
            tr("dilution.saved_message", self.language),
        )

    def export_excel(self) -> None:
        if not self.result_data:
            self._show_error(tr("dilution.error.calculate_before_export", self.language))
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_dilution.xlsx"
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("dilution.export_dialog_title", self.language),
            default_name,
            "Excel Workbook (*.xlsx)",
        )
        if not path:
            return
        try:
            export_experiment_to_excel(path, self._experiment_info(), self.input_data, self.result_data, self.notes.toPlainText())
        except Exception as exc:  # noqa: BLE001 - GUI should show friendly errors.
            self._show_error(tr("dilution.error.export_failed", self.language).format(error=exc))
            return
        QMessageBox.information(
            self,
            tr("dilution.export_done_title", self.language),
            tr("dilution.export_done_message", self.language).format(path=path),
        )

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, tr("dilution.error_title", self.language), message)
