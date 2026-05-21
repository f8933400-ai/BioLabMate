import pytest

from src.calculations.dilution import (
    CalculationError,
    calculate_c1v1,
    calculate_serial_dilution,
)


def test_c1v1_dilution_calculates_stock_and_diluent_volume():
    result = calculate_c1v1(stock_concentration=100, target_concentration=10, final_volume=50)

    assert result.stock_volume == pytest.approx(5)
    assert result.diluent_volume == pytest.approx(45)
    assert result.final_volume == pytest.approx(50)


@pytest.mark.parametrize(
    ("stock_concentration", "target_concentration", "final_volume"),
    [
        (0, 10, 50),
        (100, 0, 50),
        (100, 10, 0),
        (-100, 10, 50),
        (100, -10, 50),
        (100, 10, -50),
    ],
)
def test_c1v1_rejects_invalid_volume_or_concentration(stock_concentration, target_concentration, final_volume):
    with pytest.raises(CalculationError):
        calculate_c1v1(stock_concentration, target_concentration, final_volume)


def test_c1v1_rejects_target_higher_than_stock():
    with pytest.raises(CalculationError):
        calculate_c1v1(stock_concentration=10, target_concentration=100, final_volume=50)


def test_serial_dilution_calculates_gradient():
    rows = calculate_serial_dilution(start_concentration=100, dilution_factor=10, steps=3, final_volume=1)

    assert len(rows) == 3
    assert rows[0]["concentration"] == pytest.approx(10)
    assert rows[2]["cumulative_dilution"] == pytest.approx(1000)
    assert rows[0]["transfer_volume"] == pytest.approx(0.1)
    assert rows[0]["diluent_volume"] == pytest.approx(0.9)


@pytest.mark.parametrize("steps", [0, -1, 1.5, "2.5", float("nan"), float("inf")])
def test_serial_dilution_rejects_invalid_steps(steps):
    with pytest.raises(CalculationError):
        calculate_serial_dilution(start_concentration=100, dilution_factor=10, steps=steps, final_volume=1)
