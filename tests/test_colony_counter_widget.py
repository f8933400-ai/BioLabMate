import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import cv2
import numpy as np
import pytest
from PySide6.QtWidgets import QApplication

from src.calculations.colony_counter import ColonyCounterError
from src.database import DatabaseManager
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
    assert widget.min_area.text() == "8"
    assert widget.min_circularity.text() == "0.25"
    assert widget.quick_status.text() == "等待导入：选择图片后会自动计数并计算 CFU/mL"
    assert widget.quick_review_hint.text() == "候选计数需人工复核，漏检可在高级设置中补加。"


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

    assert widget.input_tabs.tabText(0) == "快速计数"
    assert "已完成：" in widget.quick_status.text()
    assert "auto_count=3" in widget.quick_status.text()


def test_colony_counter_invalid_settings_message_is_localized(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    widget = ColonyCounterWidget(DatabaseManager(), language="en")
    widget.manual_threshold.setText("not-a-number")

    with pytest.raises(ColonyCounterError, match="Image-processing parameters"):
        widget._settings()
