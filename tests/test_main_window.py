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

    assert window.stack.count() == 8
    assert all(isinstance(window.stack.widget(index), QScrollArea) for index in range(window.stack.count()))
    assert window.minimumSize().width() <= 900
    assert window.minimumSize().height() <= 600

    window.resize(900, 600)
    QApplication.processEvents()

    assert window.size().width() == 900
    assert window.size().height() == 600
