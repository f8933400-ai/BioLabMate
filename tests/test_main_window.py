import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QScrollArea

from src.ui.main_window import MainWindow


def _app():
    return QApplication.instance() or QApplication([])


def test_main_window_can_resize_below_page_size_hints(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    window = MainWindow()
    window.show()
    QApplication.processEvents()

    assert window.stack.count() == 9
    assert all(isinstance(window.stack.widget(index), QScrollArea) for index in range(window.stack.count()))
    assert window.minimumSize().width() <= 900
    assert window.minimumSize().height() <= 600

    window.resize(900, 600)
    QApplication.processEvents()

    assert window.size().width() == 900
    assert window.size().height() == 600


def _navigation_labels(window: MainWindow) -> list[str]:
    return [window.navigation.item(index).text() for index in range(window.navigation.count())]


def test_main_window_navigation_labels_in_chinese_and_english(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()

    zh_window = MainWindow(language="zh", persist_language=False)
    assert _navigation_labels(zh_window) == [
        "配液与稀释",
        "微生物 CFU",
        "标准曲线",
        "PCR Master Mix",
        "Primer / DNA Helper",
        "Plate / Lane Map",
        "Colony Counter",
        "实验历史",
        "About",
    ]

    en_window = MainWindow(language="en", persist_language=False)
    assert _navigation_labels(en_window) == [
        "Dilution",
        "Microbial CFU",
        "Standard Curve",
        "PCR Master Mix",
        "Primer / DNA Helper",
        "Plate / Lane Map",
        "Colony Counter",
        "History",
        "About",
    ]
    about = en_window.stack.widget(8).widget()
    assert "Project boundary statement" in about.body.text()


def test_main_window_smoke_starts_in_chinese_and_english_and_switches_pages(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()

    expectations = {
        "zh": [
            "配液与稀释",
            "微生物 CFU",
            "标准曲线",
            "PCR Master Mix",
            "Primer / DNA Helper",
            "Plate / Lane Map",
            "Colony Counter",
            "实验历史",
            "About",
        ],
        "en": [
            "Dilution",
            "Microbial CFU",
            "Standard Curve",
            "PCR Master Mix",
            "Primer / DNA Helper",
            "Plate / Lane Map",
            "Colony Counter",
            "History",
            "About",
        ],
    }

    for language, expected_labels in expectations.items():
        window = MainWindow(language=language, persist_language=False)
        assert window.stack.count() == len(expected_labels)
        assert _navigation_labels(window) == expected_labels
        for index in range(window.stack.count()):
            window.navigation.setCurrentRow(index)
            QApplication.processEvents()
            assert window.stack.currentIndex() == index
            assert window._page_widget(index) is not None


def test_main_window_language_switch_keeps_user_input(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    window = MainWindow(language="zh", persist_language=False)
    colony = window.stack.widget(6).widget()
    colony.sample_id.setText("Keep-Me")

    english_index = window.language_selector.findData("en")
    window.language_selector.setCurrentIndex(english_index)
    QApplication.processEvents()

    assert _navigation_labels(window)[0] == "Dilution"
    assert colony.sample_id.text() == "Keep-Me"
    assert colony.input_tabs.tabText(0) == "Quick Count"


def test_main_window_language_switch_keeps_dilution_input_and_result(tmp_path, monkeypatch):
    monkeypatch.setenv("BIOLABMATE_DATA_DIR", str(tmp_path))
    _app()
    window = MainWindow(language="zh", persist_language=False)
    dilution = window._page_widget(0)
    dilution.stock_conc.setText("100")
    dilution.target_conc.setText("10")
    dilution.final_volume.setText("50")

    dilution.calculate_dilution()
    result_before = dilution.result_box.toPlainText()

    english_index = window.language_selector.findData("en")
    window.language_selector.setCurrentIndex(english_index)
    QApplication.processEvents()

    assert dilution.stock_conc.text() == "100"
    assert dilution.target_conc.text() == "10"
    assert dilution.final_volume.text() == "50"
    assert dilution.result_box.toPlainText() == result_before
    assert "C1V1 = C2V2" in dilution.result_box.toPlainText()
