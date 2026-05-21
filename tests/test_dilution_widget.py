import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox

from src.database import DatabaseManager
from src.ui.dilution_widget import DilutionWidget


def _app():
    return QApplication.instance() or QApplication([])


def test_dilution_widget_defaults_to_chinese_labels(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()

    widget = DilutionWidget(DatabaseManager())

    assert widget.title.text() == "配液与稀释计算器"
    assert widget.metadata_group.title() == "实验信息"
    assert widget.stock_conc_label.text() == "库存浓度 C1"
    assert widget.dilution_button.text() == "计算稀释"
    assert widget.conversion_mode.currentText() == "求质量 g"
    assert widget.serial_group.title() == "连续梯度稀释"


def test_dilution_widget_switches_to_english_and_keeps_input(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = DilutionWidget(DatabaseManager())
    widget.stock_conc.setText("250")
    widget.conversion_mode.setCurrentIndex(widget.conversion_mode.findData("molarity"))

    widget.set_language("en")

    assert widget.title.text() == "Dilution Calculator"
    assert widget.metadata_group.title() == "Experiment Info"
    assert widget.stock_conc_label.text() == "Stock concentration C1"
    assert widget.dilution_button.text() == "Calculate Dilution"
    assert widget.conversion_mode.currentText() == "Calculate molarity mol/L"
    assert widget.conversion_mode.currentData() == "molarity"
    assert widget.stock_conc.text() == "250"


def test_dilution_widget_english_error_prompt(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = DilutionWidget(DatabaseManager(), language="en")
    widget.stock_conc.setText("not-a-number")
    captured: dict[str, str] = {}

    def fake_warning(_parent, title, message):
        captured["title"] = title
        captured["message"] = message
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    widget.calculate_dilution()

    assert captured["title"] == "Input needs review"
    assert captured["message"] == "Stock concentration C1 must be a valid number."
