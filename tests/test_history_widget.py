import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openpyxl import load_workbook
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

from src.database import DatabaseManager, ExperimentRecord, to_json
from src.ui.history_widget import HistoryWidget, export_history_record_to_excel


def _app():
    return QApplication.instance() or QApplication([])


def _add_record(manager: DatabaseManager, experiment_type: str, name: str) -> int:
    return manager.add_experiment(
        ExperimentRecord(
            experiment_name=name,
            date="2026-05-21",
            operator="Student",
            experiment_type=experiment_type,
            result_summary=f"{experiment_type} result",
            notes=f"{experiment_type} notes",
            input_data_json=to_json([{"sample_id": "S1", "input_value": 12}]),
            result_data_json=to_json([{"sample_id": "S1", "result_value": 34}]),
        )
    )


def test_export_history_record_to_excel_contains_saved_payload(tmp_path):
    manager = DatabaseManager(tmp_path / "history.sqlite3")
    record_id = _add_record(manager, "Gel Lane Map", "Lane Export")
    output_path = tmp_path / "history_export.xlsx"

    export_history_record_to_excel(manager, record_id, output_path)

    workbook = load_workbook(output_path)
    assert {"Experiment_Info", "Input_Data", "Calculation_Result", "Notes"}.issubset(workbook.sheetnames)
    assert workbook["Experiment_Info"]["A3"].value == "experiment_name"
    assert workbook["Experiment_Info"]["A4"].value == "Lane Export"
    assert workbook["Input_Data"]["A3"].value == "sample_id"
    assert workbook["Calculation_Result"]["B4"].value == 34


def test_history_filter_selection_detail_and_reexport(tmp_path, monkeypatch):
    _app()
    manager = DatabaseManager(tmp_path / "history.sqlite3")
    _add_record(manager, "CFU", "CFU History")
    lane_record_id = _add_record(manager, "Gel Lane Map", "Lane History")
    output_path = tmp_path / "filtered_history_export.xlsx"
    messages: list[str] = []

    monkeypatch.setattr(
        QFileDialog,
        "getSaveFileName",
        lambda *args, **kwargs: (str(output_path), "Excel Workbook (*.xlsx)"),
    )
    monkeypatch.setattr(
        QMessageBox,
        "information",
        lambda parent, title, text, *args, **kwargs: messages.append(f"{title}: {text}"),
    )

    widget = HistoryWidget(manager)
    index = widget.filter_combo.findText("Gel Lane Map")
    assert index >= 0
    widget.filter_combo.setCurrentIndex(index)
    QApplication.processEvents()

    assert widget.table.rowCount() == 1
    assert widget.current_record_id == lane_record_id
    detail = widget.detail_box.toPlainText()
    assert "Experiment Info" in detail
    assert "Input Data" in detail
    assert "Calculation Result" in detail
    assert "Gel Lane Map notes" in detail

    widget.export_selected_record()

    assert output_path.exists()
    workbook = load_workbook(output_path)
    assert {"Experiment_Info", "Input_Data", "Calculation_Result", "Notes"}.issubset(workbook.sheetnames)
    assert messages and "导出完成" in messages[0]
