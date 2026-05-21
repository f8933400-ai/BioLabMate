import pytest

from src.calculations.standard_curve import (
    StandardCurveError,
    generate_standard_curve_plot,
    linear_regression,
    predict_concentration,
    predict_unknowns,
)


def test_standard_curve_linear_regression():
    result = linear_regression([0, 1, 2, 3], [0.1, 0.3, 0.5, 0.7])

    assert result.slope == pytest.approx(0.2)
    assert result.intercept == pytest.approx(0.1)
    assert result.n_points == 4


def test_standard_curve_r_squared():
    result = linear_regression([0, 1, 2, 3], [0.1, 0.3, 0.5, 0.7])

    assert result.r_squared == pytest.approx(1.0)


def test_unknown_sample_concentration_prediction():
    concentration = predict_concentration(absorbance=0.5, slope=0.2, intercept=0.1)

    assert concentration == pytest.approx(2.0)


def test_predict_unknowns_returns_sample_rows():
    regression = linear_regression([0, 1, 2, 3], [0.1, 0.3, 0.5, 0.7])
    rows = predict_unknowns([{"sample_id": "U1", "absorbance": 0.5}], regression, [0, 1, 2, 3])

    assert rows[0]["sample_id"] == "U1"
    assert rows[0]["absorbance"] == pytest.approx(0.5)
    assert rows[0]["predicted_concentration"] == pytest.approx(2.0)
    assert rows[0]["status"] == "In range"
    assert rows[0]["warning"] == ""


def test_predict_unknowns_warns_when_prediction_is_outside_standard_range():
    regression = linear_regression([0, 1, 2, 3], [0.1, 0.3, 0.5, 0.7])
    rows = predict_unknowns([{"sample_id": "U-high", "absorbance": 1.1}], regression, [0, 1, 2, 3])

    assert rows[0]["predicted_concentration"] == pytest.approx(5.0)
    assert rows[0]["status"] == "Out of standard range"
    assert "outside the standard range" in rows[0]["warning"]


def test_standard_curve_low_r_squared_adds_warning_without_blocking():
    result = linear_regression([0, 1, 2, 3], [0.1, 0.9, 0.2, 1.1])

    assert result.r_squared < 0.98
    assert result.warning


def test_standard_curve_rejects_identical_concentrations():
    with pytest.raises(StandardCurveError):
        linear_regression([1, 1, 1], [0.1, 0.2, 0.3])


def test_standard_curve_plot_uses_writable_matplotlib_cache(tmp_path, monkeypatch):
    monkeypatch.delenv("MPLCONFIGDIR", raising=False)
    regression = linear_regression([0, 1, 2, 3], [0.1, 0.3, 0.5, 0.7])

    output = generate_standard_curve_plot(
        [0, 1, 2, 3],
        [0.1, 0.3, 0.5, 0.7],
        regression,
        tmp_path / "standard_curve.png",
    )

    assert output.exists()
    assert (tmp_path / "matplotlib_cache").is_dir()
