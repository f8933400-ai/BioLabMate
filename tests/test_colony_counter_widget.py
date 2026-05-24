import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import cv2
import numpy as np
import pytest
from PySide6.QtWidgets import QApplication

from src.calculations.colony_counter import ColonyCounterError
from src.database import DatabaseManager
from src.i18n import tr
from src.ui.colony_counter_widget import ColonyCounterWidget


def _app():
    return QApplication.instance() or QApplication([])


def _demo_plate() -> np.ndarray:
    image = np.full((160, 160, 3), 220, dtype=np.uint8)
    for center in [(40, 40), (90, 55), (70, 115)]:
        cv2.circle(image, center, 9, (45, 45, 45), -1)
    return image


def test_colony_counter_defaults_to_student_friendly_quick_tab(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()

    widget = ColonyCounterWidget(DatabaseManager())

    assert widget.input_tabs.currentIndex() == 0
    assert widget.input_tabs.tabText(0) == "快速计数"
    assert widget.input_tabs.tabText(1) == "高级设置"
    assert widget.threshold_method.currentText() == "auto"
    assert widget.polarity.currentText() == "auto"
    assert widget.roi_mode.currentData() == "auto_plate_mask"
    assert widget.roi_mode.currentText() == "Auto plate mask"
    assert widget.min_area.text() == "8"
    assert widget.min_circularity.text() == "0.25"
    assert widget.quick_status.text() == "等待导入：选择图片后会自动计数并计算 CFU/mL"
    assert widget.quick_review_hint.text() == "候选计数需人工复核，漏检可在高级设置中补加。"
    assert widget.export_overlay_button.text() == "导出 overlay PNG"


def test_colony_counter_quick_flow_updates_count_summary(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = ColonyCounterWidget(DatabaseManager())

    widget.set_image_array(_demo_plate())
    widget.detect()

    assert widget.detection_result is not None
    assert widget.detection_result.auto_count == 3
    assert widget.cfu_result["corrected_count"] == 3
    assert "已完成" in widget.quick_status.text()
    assert "auto_count=3" in widget.quick_status.text()
    assert "corrected_count=3" in widget.quick_status.text()
    assert "CFU/mL" in widget.quick_status.text()
    assert "image_quality_flag" in widget.quick_status.text()
    assert "复核提示" in widget.quick_status.text()


def test_colony_counter_quick_status_switches_between_chinese_and_english(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = ColonyCounterWidget(DatabaseManager(), language="en")

    assert widget.input_tabs.tabText(0) == "Quick Count"
    assert widget.export_overlay_button.text() == "Export Overlay PNG"
    assert widget.quick_status.text() == "Ready: import an image to count colonies and calculate CFU/mL"
    assert widget.quick_review_hint.text() == (
        "Candidate counts require human review; add missed colonies in Advanced Settings."
    )

    widget.set_image_array(_demo_plate())
    widget.detect()

    assert "Done:" in widget.quick_status.text()
    assert "auto_count=3" in widget.quick_status.text()
    assert "corrected_count=3" in widget.quick_status.text()
    assert "image_quality_flag=Good" in widget.quick_status.text()

    widget.set_language("zh")

    assert widget.detection_result is not None
    assert widget.result_table.rowCount() == 3
    assert widget.input_tabs.tabText(0) == "快速计数"
    assert widget.export_overlay_button.text() == "导出 overlay PNG"
    assert "已完成：" in widget.quick_status.text()
    assert "auto_count=3" in widget.quick_status.text()


def test_colony_counter_invalid_settings_message_is_localized(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = ColonyCounterWidget(DatabaseManager(), language="en")
    widget.manual_threshold.setText("not-a-number")

    with pytest.raises(ColonyCounterError, match="Image-processing parameters"):
        widget._settings()


def test_colony_counter_manual_roi_payload_and_friendly_bounds_warning(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = ColonyCounterWidget(DatabaseManager(), language="en")
    messages: list[tuple[str, str]] = []
    monkeypatch.setattr(
        "src.ui.colony_counter_widget.QMessageBox.warning",
        lambda _parent, title, message: messages.append((title, message)),
    )
    widget.set_image_array(_demo_plate())
    widget.roi_mode.setCurrentIndex(widget.roi_mode.findData("manual_rectangle"))
    widget.roi_x.setText("0")
    widget.roi_y.setText("0")
    widget.roi_width.setText("70")
    widget.roi_height.setText("70")

    widget.detect()

    assert widget.detection_result is not None
    assert widget.detection_result.auto_count == 1
    payload = widget._detection_settings_payload()
    assert payload["roi_mode"] == "manual_rectangle"
    assert payload["roi_x"] == 0
    assert payload["roi_y"] == 0
    assert payload["roi_width"] == 70
    assert payload["roi_height"] == 70

    widget.roi_x.setText("120")
    widget.roi_y.setText("120")
    widget.roi_width.setText("80")
    widget.roi_height.setText("80")
    widget.detect()

    assert messages[-1] == (
        "Input needs review",
        "Manual rectangle is outside the image. Check x, y, width, and height.",
    )


def test_colony_counter_overlay_export_requires_detection(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = ColonyCounterWidget(DatabaseManager())
    messages: list[tuple[str, str]] = []
    monkeypatch.setattr(
        "src.ui.colony_counter_widget.QMessageBox.warning",
        lambda _parent, title, message: messages.append((title, message)),
    )

    widget.export_overlay_png()

    assert messages == [(tr("colony.error_title", "zh"), "请先检测菌落，再导出 overlay 图。")]


def test_colony_counter_overlay_export_writes_nonempty_png(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = ColonyCounterWidget(DatabaseManager(), language="en")
    output_path = tmp_path / "overlay_export.png"
    messages: list[tuple[str, str]] = []
    monkeypatch.setattr(
        "src.ui.colony_counter_widget.QFileDialog.getSaveFileName",
        lambda *_args, **_kwargs: (str(output_path), "PNG Image (*.png)"),
    )
    monkeypatch.setattr(
        "src.ui.colony_counter_widget.QMessageBox.information",
        lambda _parent, title, message: messages.append((title, message)),
    )

    widget.set_image_array(_demo_plate())
    widget.detect()
    widget.export_overlay_png()

    assert output_path.exists()
    assert output_path.stat().st_size > 0
    assert cv2.imread(str(output_path)) is not None
    assert widget.overlay_export_path == output_path
    assert messages
    assert messages[-1][0] == "Export Complete"


def test_colony_counter_overlay_export_appends_png_suffix(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = ColonyCounterWidget(DatabaseManager())
    output_path = tmp_path / "overlay_export"
    monkeypatch.setattr(
        "src.ui.colony_counter_widget.QFileDialog.getSaveFileName",
        lambda *_args, **_kwargs: (str(output_path), "PNG Image (*.png)"),
    )
    monkeypatch.setattr("src.ui.colony_counter_widget.QMessageBox.information", lambda *_args: None)

    widget.set_image_array(_demo_plate())
    widget.detect()
    widget.export_overlay_png()

    expected_path = output_path.with_suffix(".png")
    assert expected_path.exists()
    assert expected_path.stat().st_size > 0
    assert widget._detection_settings_payload()["overlay_export_path"] == str(expected_path)
