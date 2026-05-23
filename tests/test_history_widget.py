import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from openpyxl import load_workbook
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

from src.database import DatabaseManager, ExperimentRecord, to_json
from src.ui.history_widget import ALL_FILTER, HistoryWidget, export_history_record_to_excel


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


def test_history_widget_defaults_to_chinese_labels(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    manager = DatabaseManager(tmp_path / "history.sqlite3")
    _add_record(manager, "CFU", "CFU History")

    widget = HistoryWidget(manager)

    assert widget.title.text() == "实验历史"
    assert widget.filter_label.text() == "实验类型"
    assert widget.filter_combo.itemText(0) == "全部"
    assert widget.filter_combo.itemData(0) == ALL_FILTER
    assert widget.refresh_button.text() == "刷新"
    assert widget.export_button.text() == "从历史重新导出 Excel"
    assert widget.table.horizontalHeaderItem(1).text() == "实验名称"
    assert widget.table.horizontalHeaderItem(5).text() == "结果摘要"
    assert "实验信息" in widget.detail_box.toPlainText()


def test_history_widget_switches_to_english_labels(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    manager = DatabaseManager(tmp_path / "history.sqlite3")
    _add_record(manager, "Standard Curve", "Curve History")

    widget = HistoryWidget(manager)
    widget.set_language("en")

    assert widget.title.text() == "History"
    assert widget.filter_label.text() == "Experiment Type"
    assert widget.filter_combo.itemText(0) == "All"
    assert widget.filter_combo.itemData(0) == ALL_FILTER
    assert widget.refresh_button.text() == "Refresh"
    assert widget.export_button.text() == "Re-export Excel from History"
    assert widget.table.horizontalHeaderItem(1).text() == "Experiment Name"
    assert widget.table.horizontalHeaderItem(5).text() == "Result Summary"
    assert "Experiment Info" in widget.detail_box.toPlainText()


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

    widget = HistoryWidget(manager, language="en")
    index = widget.filter_combo.findData("Gel Lane Map")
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
    assert workbook["Input_Data"]["A3"].value == "sample_id"
    assert messages and "Export Complete" in messages[0]


def test_history_language_switch_preserves_filter_selection_and_detail(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    manager = DatabaseManager(tmp_path / "history.sqlite3")
    _add_record(manager, "CFU", "CFU History")
    lane_record_id = _add_record(manager, "Gel Lane Map", "Lane History")

    widget = HistoryWidget(manager)
    index = widget.filter_combo.findData("Gel Lane Map")
    widget.filter_combo.setCurrentIndex(index)
    QApplication.processEvents()

    assert widget.current_record_id == lane_record_id
    assert widget.table.rowCount() == 1
    assert "实验信息" in widget.detail_box.toPlainText()

    widget.set_language("en")

    assert widget.filter_combo.currentData() == "Gel Lane Map"
    assert widget.current_record_id == lane_record_id
    assert widget.table.rowCount() == 1
    assert widget.table.item(0, 1).text() == "Lane History"
    assert "Experiment Info" in widget.detail_box.toPlainText()
    assert "Lane History" in widget.detail_box.toPlainText()


def test_history_all_filter_uses_stable_internal_value(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    manager = DatabaseManager(tmp_path / "history.sqlite3")
    _add_record(manager, "CFU", "CFU History")
    _add_record(manager, "PCR Master Mix", "PCR History")
    widget = HistoryWidget(manager)
    calls: list[str | None] = []

    def spy_list_experiments(experiment_type=None):
        calls.append(experiment_type)
        return DatabaseManager.list_experiments(manager, experiment_type)

    monkeypatch.setattr(manager, "list_experiments", spy_list_experiments)
    widget.set_language("en")
    all_index = widget.filter_combo.findData(ALL_FILTER)
    widget.filter_combo.setCurrentIndex(all_index)
    widget.refresh_records()

    assert widget.filter_combo.currentText() == "All"
    assert widget.filter_combo.currentData() == ALL_FILTER
    assert calls[-1] is None
    assert widget.table.rowCount() == 2


def test_history_export_failure_uses_english_prompt(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    manager = DatabaseManager(tmp_path / "history.sqlite3")
    _add_record(manager, "CFU", "CFU History")
    widget = HistoryWidget(manager, language="en")
    output_path = tmp_path / "should_not_exist.xlsx"
    warnings: list[str] = []

    monkeypatch.setattr(
        QFileDialog,
        "getSaveFileName",
        lambda *args, **kwargs: (str(output_path), "Excel Workbook (*.xlsx)"),
    )

    def fail_export(*_args, **_kwargs):
        raise RuntimeError("simulated export failure")

    monkeypatch.setattr("src.ui.history_widget.export_history_record_to_excel", fail_export)
    monkeypatch.setattr(
        QMessageBox,
        "warning",
        lambda parent, title, text, *args, **kwargs: warnings.append(f"{title}: {text}"),
    )

    widget.export_selected_record()

    assert warnings
    assert warnings[0].startswith("Export Failed: Export failed: simulated export failure")
