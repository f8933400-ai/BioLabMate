"""Primer / DNA helper page."""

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

from src.calculations.primer_dna import (
    PrimerDNAError,
    PrimerDilutionResult,
    PrimerPairAnalysis,
    analyze_primer_pair,
    calculate_primer_dilution,
    dilution_result_row,
    primer_analysis_rows,
)
from src.database import DatabaseManager, ExperimentRecord, to_json
from src.export_excel import export_experiment_to_excel
from src.i18n import normalize_language, tr
from src.utils import timestamp_for_filename


class PrimerDNAWidget(QWidget):
    experiment_type = "Primer / DNA Helper"

    def __init__(self, database: DatabaseManager, language: str | None = None) -> None:
        super().__init__()
        self.database = database
        self.language = normalize_language(language)
        self.pair_result: PrimerPairAnalysis | None = None
        self.dilution_result: PrimerDilutionResult | None = None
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
        calculators.addWidget(self._build_sequence_group(), stretch=2)
        calculators.addWidget(self._build_dilution_group(), stretch=1)
        layout.addLayout(calculators)

        self.result_group = QGroupBox()
        result_layout = QVBoxLayout(self.result_group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        result_layout.addWidget(self.result_box)

        buttons = QHBoxLayout()
        self.calculate_button = QPushButton()
        self.calculate_button.clicked.connect(self.calculate)
        self.save_button = QPushButton()
        self.save_button.clicked.connect(self.save_record)
        self.export_button = QPushButton()
        self.export_button.clicked.connect(self.export_excel)
        buttons.addWidget(self.calculate_button)
        buttons.addWidget(self.save_button)
        buttons.addWidget(self.export_button)
        buttons.addStretch(1)
        result_layout.addLayout(buttons)
        layout.addWidget(self.result_group, stretch=1)
        self.set_language(self.language)

    def _build_metadata_group(self) -> QGroupBox:
        self.metadata_group = QGroupBox()
        grid = QGridLayout(self.metadata_group)
        self.experiment_name = QLineEdit("Primer DNA Practice")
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

    def _build_sequence_group(self) -> QGroupBox:
        self.sequence_group = QGroupBox()
        form = QFormLayout(self.sequence_group)
        self.forward_sequence = QTextEdit("ATGCGTACGTAGCTAGCTAG")
        self.forward_sequence.setFixedHeight(82)
        self.reverse_sequence = QTextEdit("CGATCGTACGTAGCATCGTA")
        self.reverse_sequence.setFixedHeight(82)
        self.forward_sequence_label = QLabel()
        self.reverse_sequence_label = QLabel()
        form.addRow(self.forward_sequence_label, self.forward_sequence)
        form.addRow(self.reverse_sequence_label, self.reverse_sequence)
        return self.sequence_group

    def _build_dilution_group(self) -> QGroupBox:
        self.dilution_group = QGroupBox()
        form = QFormLayout(self.dilution_group)
        self.stock_concentration = QLineEdit("100")
        self.target_concentration = QLineEdit("10")
        self.final_volume = QLineEdit("50")
        self.stock_concentration_label = QLabel()
        self.target_concentration_label = QLabel()
        self.final_volume_label = QLabel()
        form.addRow(self.stock_concentration_label, self.stock_concentration)
        form.addRow(self.target_concentration_label, self.target_concentration)
        form.addRow(self.final_volume_label, self.final_volume)
        return self.dilution_group

    def set_language(self, language: str) -> None:
        self.language = normalize_language(language)
        self.title.setText(tr("primer.title", self.language))
        self.metadata_group.setTitle(tr("primer.experiment_info", self.language))
        self.experiment_name_label.setText(tr("primer.experiment_name", self.language))
        self.date_label.setText(tr("primer.date", self.language))
        self.operator_label.setText(tr("primer.operator", self.language))
        self.notes_label.setText(tr("primer.notes", self.language))
        self.sequence_group.setTitle(tr("primer.sequence_group", self.language))
        self.forward_sequence_label.setText(tr("primer.forward_sequence", self.language))
        self.reverse_sequence_label.setText(tr("primer.reverse_sequence", self.language))
        self.dilution_group.setTitle(tr("primer.dilution_group", self.language))
        self.stock_concentration_label.setText(tr("primer.stock_concentration", self.language))
        self.target_concentration_label.setText(tr("primer.target_concentration", self.language))
        self.final_volume_label.setText(tr("primer.final_volume", self.language))
        self.result_group.setTitle(tr("primer.results", self.language))
        self.calculate_button.setText(tr("primer.calculate", self.language))
        self.save_button.setText(tr("primer.save_history", self.language))
        self.export_button.setText(tr("primer.export_excel", self.language))
        if self.result_data:
            self._refresh_result_text()

    def _experiment_info(self) -> dict[str, object]:
        return {
            "experiment_name": self.experiment_name.text().strip() or "Untitled Experiment",
            "date": self.date.date().toString("yyyy-MM-dd"),
            "operator": self.operator.text().strip() or "Student",
            "experiment_type": self.experiment_type,
        }

    def calculate(self) -> None:
        try:
            self.pair_result = analyze_primer_pair(
                self.forward_sequence.toPlainText(),
                self.reverse_sequence.toPlainText(),
            )
            self.dilution_result = calculate_primer_dilution(
                self.stock_concentration.text(),
                self.target_concentration.text(),
                self.final_volume.text(),
            )
        except PrimerDNAError as exc:
            self._show_error(self._translate_error(str(exc)))
            return

        self.input_data = [
            {
                "forward primer": self.pair_result.forward.sequence,
                "reverse primer": self.pair_result.reverse.sequence if self.pair_result.reverse else "",
                "stock concentration": self.dilution_result.stock_concentration,
                "target working concentration": self.dilution_result.target_concentration,
                "final volume": self.dilution_result.final_volume,
                "tm_note": "Simple Tm estimate only; use formal primer design software for final review.",
            }
        ]
        self.result_data = primer_analysis_rows(self.pair_result) + [dilution_result_row(self.dilution_result)]
        self._refresh_result_text()

    def _refresh_result_text(self) -> None:
        if self.pair_result is None or self.dilution_result is None:
            return
        forward = self.pair_result.forward
        reverse = self.pair_result.reverse
        lines = [
            tr("primer.result.heading", self.language),
            tr("primer.result.tm_note", self.language),
            "",
            self._primer_line("forward primer", forward),
        ]
        if reverse is not None:
            lines.append(self._primer_line("reverse primer", reverse))
        else:
            lines.append(tr("primer.result.no_reverse", self.language))
        all_warning_codes = list(forward.warnings)
        if reverse is not None:
            all_warning_codes.extend(reverse.warnings)
        all_warning_codes.extend(self.pair_result.pair_warnings)
        warning_text = self._warning_text(all_warning_codes)
        lines.extend(
            [
                "",
                tr("primer.result.warnings", self.language).format(warnings=warning_text),
                "",
                tr("primer.result.dilution_heading", self.language),
                tr("primer.result.dilution_line", self.language).format(
                    stock_volume=self.dilution_result.stock_volume,
                    diluent_volume=self.dilution_result.diluent_volume,
                ),
            ]
        )
        self.result_summary = tr("primer.result.summary", self.language).format(
            length=forward.length,
            gc=forward.gc_percent,
            tm=forward.tm_c,
        )
        self.result_box.setPlainText("\n".join(lines))

    def _primer_line(self, primer_name: str, analysis) -> str:
        return tr("primer.result.primer_line", self.language).format(
            primer=primer_name,
            length=analysis.length,
            gc=analysis.gc_percent,
            at=analysis.at_percent,
            tm=analysis.tm_c,
            reverse_complement=analysis.reverse_complement,
        )

    def _warning_text(self, warning_codes: list[str]) -> str:
        if not warning_codes:
            return tr("primer.warning.none", self.language)
        labels: list[str] = []
        for code in dict.fromkeys(warning_codes):
            labels.append(tr(f"primer.warning.{code}", self.language))
        return "; ".join(labels)

    def _translate_error(self, message: str) -> str:
        direct_messages = {
            "Forward primer is required.": "primer.error.forward_required",
            "Reverse primer is required.": "primer.error.reverse_required",
            "Sequence may contain only A/T/G/C/N.": "primer.error.invalid_sequence",
            "Target working concentration cannot exceed stock concentration.": "primer.error.target_exceeds_stock",
        }
        if message in direct_messages:
            return tr(direct_messages[message], self.language)
        field_keys = {
            "Stock concentration": "primer.stock_concentration",
            "Target working concentration": "primer.target_concentration",
            "Final volume": "primer.final_volume",
        }
        for english_field, field_key in field_keys.items():
            field_name = tr(field_key, self.language)
            if message == f"{english_field} must be a valid number.":
                return tr("primer.error.invalid_number", self.language).format(field=field_name)
            if message == f"{english_field} must be greater than 0.":
                return tr("primer.error.positive", self.language).format(field=field_name)
        return message

    def save_record(self) -> None:
        if not self.result_data:
            self._show_error(tr("primer.error.calculate_before_save", self.language))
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
            tr("primer.saved_title", self.language),
            tr("primer.saved_message", self.language),
        )

    def export_excel(self) -> None:
        if not self.result_data:
            self._show_error(tr("primer.error.calculate_before_export", self.language))
            return
        default_name = timestamp_for_filename(self.experiment_name.text()) + "_primer_dna_helper.xlsx"
        path, _ = QFileDialog.getSaveFileName(
            self,
            tr("primer.export_dialog_title", self.language),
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
            )
        except Exception as exc:  # noqa: BLE001
            self._show_error(tr("primer.error.export_failed", self.language).format(error=exc))
            return
        QMessageBox.information(
            self,
            tr("primer.export_done_title", self.language),
            tr("primer.export_done_message", self.language).format(path=path),
        )

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, tr("primer.error_title", self.language), message)
