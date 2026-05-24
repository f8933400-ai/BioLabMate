import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openpyxl import load_workbook
from PySide6.QtWidgets import QApplication, QMessageBox

from src.database import DatabaseManager
from src.ui.primer_dna_widget import PrimerDNAWidget


def _app():
    return QApplication.instance() or QApplication([])


def test_primer_widget_defaults_to_chinese_labels(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()

    widget = PrimerDNAWidget(DatabaseManager())

    assert widget.title.text() == "Primer / DNA Helper"
    assert widget.metadata_group.title() == "实验信息"
    assert widget.sequence_group.title() == "Primer / DNA 序列"
    assert widget.forward_sequence_label.text() == "forward primer sequence"
    assert widget.dilution_group.title() == "Primer 稀释计算"
    assert widget.calculate_button.text() == "计算 Primer / DNA"


def test_primer_widget_switches_to_english_and_keeps_input(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = PrimerDNAWidget(DatabaseManager())
    widget.forward_sequence.setPlainText("ATGC ATGC")
    widget.reverse_sequence.setPlainText("GCTA")
    widget.notes.setPlainText("Keep primer notes")

    widget.set_language("en")

    assert widget.metadata_group.title() == "Experiment Info"
    assert widget.sequence_group.title() == "Primer / DNA Sequences"
    assert widget.reverse_sequence_label.text() == "reverse primer sequence (optional)"
    assert widget.dilution_group.title() == "Primer Dilution Calculator"
    assert widget.calculate_button.text() == "Calculate Primer / DNA"
    assert widget.forward_sequence.toPlainText() == "ATGC ATGC"
    assert widget.reverse_sequence.toPlainText() == "GCTA"
    assert widget.notes.toPlainText() == "Keep primer notes"


def test_primer_widget_result_rerenders_when_language_changes(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = PrimerDNAWidget(DatabaseManager())

    widget.calculate()
    assert "Primer / DNA 计算结果" in widget.result_box.toPlainText()

    widget.set_language("en")

    assert "Primer / DNA Results" in widget.result_box.toPlainText()
    assert "Tm is a simple estimate" in widget.result_box.toPlainText()
    assert "forward primer length" in widget.result_summary


def test_primer_widget_english_error_prompt(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = PrimerDNAWidget(DatabaseManager(), language="en")
    widget.forward_sequence.setPlainText("ATGX")
    captured: dict[str, str] = {}

    def fake_warning(_parent, title, message):
        captured["title"] = title
        captured["message"] = message
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    widget.calculate()

    assert captured["title"] == "Input needs review"
    assert captured["message"] == "Sequence may contain only A/T/G/C/N."


def test_primer_widget_save_history_and_export_excel_smoke(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    database = DatabaseManager()
    widget = PrimerDNAWidget(database)
    output_path = tmp_path / "primer_report.xlsx"
    monkeypatch.setattr(QMessageBox, "information", lambda *_args: None)
    monkeypatch.setattr(
        "src.ui.primer_dna_widget.QFileDialog.getSaveFileName",
        lambda *_args, **_kwargs: (str(output_path), "Excel Workbook (*.xlsx)"),
    )

    widget.calculate()
    widget.save_record()
    widget.export_excel()

    records = database.list_experiments("Primer / DNA Helper")
    assert len(records) == 1
    assert records[0]["experiment_type"] == "Primer / DNA Helper"
    assert "forward primer" in records[0]["input_data_json"]
    assert "reverse_complement" in records[0]["result_data_json"]

    workbook = load_workbook(output_path)
    assert {"Experiment_Info", "Input_Data", "Calculation_Result", "Notes"}.issubset(workbook.sheetnames)
