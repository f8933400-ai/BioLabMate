import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox

from src.database import DatabaseManager
from src.ui.cfu_widget import CFUWidget


def _app():
    return QApplication.instance() or QApplication([])


def _table_headers(widget: CFUWidget) -> list[str]:
    return [widget.table.horizontalHeaderItem(index).text() for index in range(widget.table.columnCount())]


def test_cfu_widget_defaults_to_chinese_labels(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()

    widget = CFUWidget(DatabaseManager())

    assert widget.title.text() == "微生物 CFU 计算器"
    assert widget.metadata_group.title() == "实验信息"
    assert widget.input_group.title() == "平板数据"
    assert _table_headers(widget) == ["sample_id", "dilution_factor", "plated_volume_ml", "菌落数"]
    assert widget.calculate_button.text() == "计算 CFU"
    assert widget.export_csv_button.text() == "导出结果 CSV"


def test_cfu_widget_switches_to_english_and_keeps_table_input(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = CFUWidget(DatabaseManager())
    widget.experiment_name.setText("Keep CFU")
    widget.table.item(0, 0).setText("Keep-S1")
    widget.table.item(0, 3).setText("51")

    widget.set_language("en")

    assert widget.title.text() == "Microbial CFU Calculator"
    assert widget.metadata_group.title() == "Experiment Info"
    assert widget.input_group.title() == "Plate Data"
    assert _table_headers(widget) == ["sample_id", "dilution_factor", "plated_volume_ml", "Colonies"]
    assert widget.calculate_button.text() == "Calculate CFU"
    assert widget.export_excel_button.text() == "Export Excel"
    assert widget.experiment_name.text() == "Keep CFU"
    assert widget.table.item(0, 0).text() == "Keep-S1"
    assert widget.table.item(0, 3).text() == "51"


def test_cfu_widget_rerenders_result_summary_when_language_changes(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = CFUWidget(DatabaseManager())

    widget.calculate()
    assert "单平板结果" in widget.result_box.toPlainText()

    widget.set_language("en")

    assert "Plate Results" in widget.result_box.toPlainText()
    assert "Sample Summary" in widget.result_box.toPlainText()
    assert "CFU/mL" in widget.result_summary


def test_cfu_widget_english_error_prompt(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = CFUWidget(DatabaseManager(), language="en")
    widget.table.setRowCount(0)
    captured: dict[str, str] = {}

    def fake_warning(_parent, title, message):
        captured["title"] = title
        captured["message"] = message
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    widget.calculate()

    assert captured["title"] == "Input needs review"
    assert captured["message"] == "Please enter at least one plate row."
