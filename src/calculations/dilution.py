"""Dilution and concentration conversion calculations."""

from __future__ import annotations

from dataclasses import dataclass
import math


class CalculationError(ValueError):
    """Raised when a calculation input is invalid."""


@dataclass(frozen=True)
class DilutionResult:
    stock_volume: float
    diluent_volume: float
    final_volume: float
    process: str


def _positive_number(value: float, field_name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise CalculationError(f"{field_name} must be a number.") from exc

    if not math.isfinite(number):
        raise CalculationError(f"{field_name} must be finite.")
    if number <= 0:
        raise CalculationError(f"{field_name} must be greater than 0.")
    return number


def _non_negative_number(value: float, field_name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise CalculationError(f"{field_name} must be a number.") from exc

    if not math.isfinite(number):
        raise CalculationError(f"{field_name} must be finite.")
    if number < 0:
        raise CalculationError(f"{field_name} cannot be negative.")
    return number


def _positive_integer(value: int | float | str, field_name: str) -> int:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise CalculationError(f"{field_name} must be a positive integer.") from exc

    if not math.isfinite(number):
        raise CalculationError(f"{field_name} must be finite.")
    if number <= 0 or not number.is_integer():
        raise CalculationError(f"{field_name} must be a positive integer.")
    return int(number)


def calculate_c1v1(stock_concentration: float, target_concentration: float, final_volume: float) -> DilutionResult:
    """Calculate stock and diluent volume using C1V1 = C2V2.

    Concentration units only need to be internally consistent. Volume units are
    preserved in the returned result.
    """

    c1 = _positive_number(stock_concentration, "Stock concentration")
    c2 = _positive_number(target_concentration, "Target concentration")
    v2 = _positive_number(final_volume, "Final volume")

    if c2 > c1:
        raise CalculationError("Target concentration cannot exceed stock concentration for a dilution.")

    v1 = c2 * v2 / c1
    diluent = v2 - v1
    if v1 <= 0 or diluent < 0:
        raise CalculationError("Calculated volumes are invalid. Please check the concentrations and final volume.")

    process = (
        "C1V1 = C2V2\n"
        f"V1 = ({c2:g} x {v2:g}) / {c1:g} = {v1:g}\n"
        f"Add {v1:g} stock solution and {diluent:g} diluent to reach {v2:g} total volume."
    )
    return DilutionResult(stock_volume=v1, diluent_volume=diluent, final_volume=v2, process=process)


def calculate_mass_from_molarity(molarity_m: float, molecular_weight_g_mol: float, volume_l: float) -> float:
    """Return required mass in grams from molarity, molecular weight, and volume."""

    molarity = _positive_number(molarity_m, "Molarity")
    molecular_weight = _positive_number(molecular_weight_g_mol, "Molecular weight")
    volume = _positive_number(volume_l, "Volume")
    return molarity * molecular_weight * volume


def calculate_molarity_from_mass(mass_g: float, molecular_weight_g_mol: float, volume_l: float) -> float:
    """Return molarity in mol/L from mass, molecular weight, and volume."""

    mass = _non_negative_number(mass_g, "Mass")
    molecular_weight = _positive_number(molecular_weight_g_mol, "Molecular weight")
    volume = _positive_number(volume_l, "Volume")
    return mass / (molecular_weight * volume)


def calculate_molecular_weight(mass_g: float, molarity_m: float, volume_l: float) -> float:
    """Return molecular weight in g/mol from mass, molarity, and volume."""

    mass = _positive_number(mass_g, "Mass")
    molarity = _positive_number(molarity_m, "Molarity")
    volume = _positive_number(volume_l, "Volume")
    return mass / (molarity * volume)


def calculate_serial_dilution(
    start_concentration: float,
    dilution_factor: float,
    steps: int | float | str,
    final_volume: float,
) -> list[dict[str, float | int]]:
    """Calculate a serial dilution plan.

    ``dilution_factor`` is the per-step factor, for example 10 for a ten-fold
    dilution. ``final_volume`` is the target volume in each tube or well.
    """

    start = _positive_number(start_concentration, "Start concentration")
    factor = _positive_number(dilution_factor, "Dilution factor")
    final = _positive_number(final_volume, "Final volume")

    if factor <= 1:
        raise CalculationError("Dilution factor must be greater than 1 for serial dilution.")
    step_count = _positive_integer(steps, "Steps")

    transfer = final / factor
    diluent = final - transfer
    if transfer <= 0 or diluent <= 0:
        raise CalculationError("Calculated transfer or diluent volume is invalid.")

    rows: list[dict[str, float | int]] = []
    for step in range(1, step_count + 1):
        cumulative = factor**step
        concentration = start / cumulative
        rows.append(
            {
                "step": step,
                "cumulative_dilution": cumulative,
                "concentration": concentration,
                "transfer_volume": transfer,
                "diluent_volume": diluent,
                "final_volume": final,
            }
        )
    return rows
