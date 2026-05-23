import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox

from src.database import DatabaseManager
from src.ui.pcr_widget import PCRWidget


def _app():
    return QApplication.instance() or QApplication([])


def test_pcr_widget_defaults_to_chinese_labels(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()

    widget = PCRWidget(DatabaseManager())

    assert widget.title.text() == "PCR Master Mix 计算器"
    assert widget.metadata_group.title() == "实验信息"
    assert widget.reaction_group.title() == "反应设置"
    assert widget.sample_count_label.text() == "样本数"
    assert widget.reaction_volume_label.text() == "每管反应体积 uL"
    assert widget.component_group.title() == "每管组分体积 uL"
    assert widget.buffer_label.text() == "buffer uL"
    assert widget.calculate_button.text() == "计算 master mix"


def test_pcr_widget_switches_to_english_and_keeps_input(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = PCRWidget(DatabaseManager())
    widget.sample_count.setText("11")
    widget.buffer.setText("6.5")
    widget.notes.setPlainText("Keep PCR notes")

    widget.set_language("en")

    assert widget.title.text() == "PCR Master Mix Calculator"
    assert widget.metadata_group.title() == "Experiment Info"
    assert widget.reaction_group.title() == "Reaction Setup"
    assert widget.sample_count_label.text() == "Sample count"
    assert widget.reaction_volume_label.text() == "Reaction volume per tube uL"
    assert widget.component_group.title() == "Per-tube component volumes uL"
    assert widget.buffer_label.text() == "buffer uL"
    assert widget.calculate_button.text() == "Calculate master mix"
    assert widget.sample_count.text() == "11"
    assert widget.buffer.text() == "6.5"
    assert widget.notes.toPlainText() == "Keep PCR notes"


def test_pcr_widget_result_rerenders_when_language_changes(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = PCRWidget(DatabaseManager())

    widget.calculate()
    assert "PCR Master Mix 计算结果" in widget.result_box.toPlainText()
    assert "每管体系与 master mix 总量" in widget.result_box.toPlainText()

    widget.set_language("en")

    result_text = widget.result_box.toPlainText()
    assert "PCR Master Mix Results" in result_text
    assert "Effective reaction count with overage" in result_text
    assert "master mix total" in result_text
    assert "uL" in widget.result_summary


def test_pcr_widget_english_error_prompt(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = PCRWidget(DatabaseManager(), language="en")
    widget.sample_count.setText("0")
    captured: dict[str, str] = {}

    def fake_warning(_parent, title, message):
        captured["title"] = title
        captured["message"] = message
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    widget.calculate()

    assert captured["title"] == "Input needs review"
    assert captured["message"] == "Sample count must be a positive integer."
