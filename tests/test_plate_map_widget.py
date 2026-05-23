import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox

from src.database import DatabaseManager
from src.ui.plate_map_widget import PlateMapWidget


def _app():
    return QApplication.instance() or QApplication([])


def test_plate_map_widget_defaults_to_chinese_labels(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()

    widget = PlateMapWidget(DatabaseManager())

    assert widget.title.text() == "Plate / Lane Map"
    assert widget.mode_label.text() == "模式"
    assert widget.metadata_group.title() == "实验信息"
    assert widget.plate_input_group.title() == "96 孔板排版参数"
    assert widget.sample_prefix_label.text() == "样本前缀"
    assert widget.blank_count_label.text() == "Blank 数量"
    assert widget.calculate_buttons[0].text() == "生成排版"
    assert widget.clear_buttons[0].text() == "清空结果"


def test_plate_map_widget_switches_to_english_and_keeps_input_and_mode(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = PlateMapWidget(DatabaseManager())
    widget.mode_combo.setCurrentIndex(1)
    widget.lane_sample_prefix.setText("LaneKeep")
    widget.marker_lane_count.setText("2")
    widget.notes.setPlainText("Keep plate notes")

    widget.set_language("en")

    assert widget.mode_combo.currentIndex() == 1
    assert widget.mode_combo.currentText() == "Gel Lane Map"
    assert widget.metadata_group.title() == "Experiment Info"
    assert widget.lane_input_group.title() == "Gel Lane Map Parameters"
    assert widget.lane_count_label.text() == "Lane count"
    assert widget.marker_lane_count_label.text() == "Marker / Ladder lane count"
    assert widget.calculate_buttons[1].text() == "Generate Map"
    assert widget.clear_buttons[1].text() == "Clear Results"
    assert widget.lane_sample_prefix.text() == "LaneKeep"
    assert widget.marker_lane_count.text() == "2"
    assert widget.notes.toPlainText() == "Keep plate notes"


def test_plate_map_widget_result_rerenders_when_language_changes(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = PlateMapWidget(DatabaseManager())

    widget.calculate()
    assert widget.result_data
    assert "已生成" in widget.result_box.toPlainText()
    first_well = widget.result_table.item(0, 0).text()

    widget.set_language("en")

    assert widget.result_data
    assert widget.result_table.item(0, 0).text() == first_well
    assert "Generated" in widget.result_box.toPlainText()
    assert "wells planned" in widget.result_summary
    assert widget.result_table.horizontalHeaderItem(0).text() == "well"
    assert widget.result_table.horizontalHeaderItem(1).text() == "sample_id"


def test_lane_map_widget_result_rerenders_when_language_changes(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = PlateMapWidget(DatabaseManager())
    widget.mode_combo.setCurrentIndex(1)

    widget.calculate()
    assert widget.result_data
    assert "已生成" in widget.result_box.toPlainText()

    widget.set_language("en")

    assert widget.mode_combo.currentIndex() == 1
    assert widget.result_data
    assert "Generated" in widget.result_box.toPlainText()
    assert "lanes planned" in widget.result_summary
    assert widget.result_table.horizontalHeaderItem(0).text() == "lane"
    assert widget.result_table.horizontalHeaderItem(3).text() == "expected_size_bp"


def test_plate_map_widget_english_error_prompt(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = PlateMapWidget(DatabaseManager(), language="en")
    widget.sample_prefix.setText("")
    captured: dict[str, str] = {}

    def fake_warning(_parent, title, message):
        captured["title"] = title
        captured["message"] = message
        return QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    widget.calculate()

    assert captured["title"] == "Input needs review"
    assert captured["message"] == "Sample prefix is required."
