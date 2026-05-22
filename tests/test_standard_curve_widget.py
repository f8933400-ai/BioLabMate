import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox

from src.database import DatabaseManager
from src.ui.standard_curve_widget import StandardCurveWidget


def _app():
    return QApplication.instance() or QApplication([])


def _headers(table) -> list[str]:
    return [table.horizontalHeaderItem(index).text() for index in range(table.columnCount())]


def test_standard_curve_widget_defaults_to_chinese_labels(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()

    widget = StandardCurveWidget(DatabaseManager())

    assert widget.title.text() == "标准曲线分析器"
    assert widget.metadata_group.title() == "实验信息"
    assert widget.standards_group.title() == "标准品"
    assert widget.unknown_group.title() == "未知样品"
    assert _headers(widget.standard_table) == ["concentration", "absorbance"]
    assert _headers(widget.unknown_table) == ["sample_id", "absorbance"]
    assert widget.calculate_button.text() == "分析标准曲线"
    assert widget.chart_label.text() == "标准曲线图将在这里显示"


def test_standard_curve_widget_switches_to_english_and_keeps_input(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = StandardCurveWidget(DatabaseManager())
    widget.experiment_name.setText("Keep Standard")
    widget.notes.setPlainText("Keep notes")
    widget.standard_table.item(0, 0).setText("0.25")
    widget.unknown_table.item(0, 0).setText("Keep-U1")

    widget.set_language("en")

    assert widget.title.text() == "Standard Curve Analyzer"
    assert widget.metadata_group.title() == "Experiment Info"
    assert widget.standards_group.title() == "Standards"
    assert widget.unknown_group.title() == "Unknown Samples"
    assert widget.calculate_button.text() == "Analyze Standard Curve"
    assert widget.export_chart_button.text() == "Export Chart PNG"
    assert widget.chart_label.text() == "Standard curve chart will appear here"
    assert widget.experiment_name.text() == "Keep Standard"
    assert widget.notes.toPlainText() == "Keep notes"
    assert widget.standard_table.item(0, 0).text() == "0.25"
    assert widget.unknown_table.item(0, 0).text() == "Keep-U1"


def test_standard_curve_result_rerenders_when_language_changes(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = StandardCurveWidget(DatabaseManager())

    widget.calculate()
    assert "线性回归结果" in widget.result_box.toPlainText()
    assert "未知样品浓度" in widget.result_box.toPlainText()

    widget.set_language("en")

    result_text = widget.result_box.toPlainText()
    assert "Linear Regression Results" in result_text
    assert "Unknown Sample Concentrations" in result_text
    assert "slope" in result_text
    assert "intercept" in result_text
    assert "R²" in widget.result_summary


def test_standard_curve_widget_english_error_prompt(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = StandardCurveWidget(DatabaseManager(), language="en")
    widget.standard_table.setRowCount(0)
    captured: dict[str, str] = {}

    def fake_warning(_parent, title, message):
        captured["title"] = title
        captured["message"] = message
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    widget.calculate()

    assert captured["title"] == "Input needs review"
    assert captured["message"] == "Please enter at least two standard points."
