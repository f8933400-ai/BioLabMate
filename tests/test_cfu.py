import pytest

from src.calculations.cfu import (
    CFUCalculationError,
    calculate_cfu_per_ml,
    calculate_plate_results,
    summarize_by_sample,
    summarize_cfu_values,
)


def test_cfu_per_ml_calculation():
    result = calculate_cfu_per_ml(colonies=50, dilution_factor=100000, plated_volume_ml=0.1, sample_id="S1")

    assert result.cfu_per_ml == pytest.approx(50_000_000)
    assert result.warning == "OK"


def test_cfu_rejects_invalid_inputs():
    with pytest.raises(CFUCalculationError):
        calculate_cfu_per_ml(colonies=50, dilution_factor=0, plated_volume_ml=0.1)
    with pytest.raises(CFUCalculationError):
        calculate_cfu_per_ml(colonies=50, dilution_factor=100000, plated_volume_ml=0)
    with pytest.raises(CFUCalculationError):
        calculate_cfu_per_ml(colonies=-1, dilution_factor=100000, plated_volume_ml=0.1)


@pytest.mark.parametrize("colonies", [12.7, "12.7", float("nan"), float("inf")])
def test_cfu_rejects_non_integer_or_non_finite_colony_counts(colonies):
    with pytest.raises(CFUCalculationError):
        calculate_cfu_per_ml(colonies=colonies, dilution_factor=100000, plated_volume_ml=0.1)


def test_cfu_multiple_plate_statistics_mean_sd_cv():
    summary = summarize_cfu_values("S1", [48_000_000, 50_000_000, 52_000_000])

    assert summary.mean_cfu_per_ml == pytest.approx(50_000_000)
    assert summary.sd_cfu_per_ml == pytest.approx(2_000_000)
    assert summary.cv_percent == pytest.approx(4.0)


def test_cfu_summary_by_sample_groups_plate_results():
    records = [
        {"sample_id": "S1", "dilution_factor": 100000, "plated_volume_ml": 0.1, "colonies": 48},
        {"sample_id": "S1", "dilution_factor": 100000, "plated_volume_ml": 0.1, "colonies": 52},
    ]
    plate_results = calculate_plate_results(records)
    summaries = summarize_by_sample(plate_results)

    assert len(summaries) == 1
    assert summaries[0].mean_cfu_per_ml == pytest.approx(50_000_000)


def test_cfu_warning_for_low_and_high_counts():
    low = calculate_cfu_per_ml(colonies=10, dilution_factor=1000, plated_volume_ml=0.1)
    high = calculate_cfu_per_ml(colonies=350, dilution_factor=1000, plated_volume_ml=0.1)

    assert "below" in low.warning
    assert "above" in high.warning
