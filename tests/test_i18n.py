from src.i18n import language_options, supported_languages, tr
from src.utils import friendly_float


def test_supported_languages_include_zh_and_en():
    assert supported_languages() == ("zh", "en")
    assert language_options() == [("zh", "中文"), ("en", "English")]


def test_translation_falls_back_safely():
    assert tr("nav.dilution", "zh") == "配液与稀释"
    assert tr("nav.dilution", "en") == "Dilution"
    assert tr("nav.dilution", "not-a-language") == "配液与稀释"
    assert tr("missing.translation.key", "en") == "missing.translation.key"


def test_friendly_float_error_can_follow_ui_language():
    try:
        friendly_float("not-a-number", "Volume", language="en")
    except ValueError as exc:
        assert str(exc) == "Volume must be a valid number."
    else:
        raise AssertionError("friendly_float should reject invalid numeric input")
