"""Microbial CFU calculation helpers."""

from __future__ import annotations

from dataclasses import dataclass
import math
import statistics
from typing import Iterable


class CFUCalculationError(ValueError):
    """Raised when a CFU input is invalid."""


LOW_COUNT_THRESHOLD = 30
HIGH_COUNT_THRESHOLD = 300


@dataclass(frozen=True)
class CFUPlateResult:
    sample_id: str
    dilution_factor: float
    plated_volume_ml: float
    colonies: int
    cfu_per_ml: float
    warning: str


@dataclass(frozen=True)
class CFUSummary:
    sample_id: str
    plate_count: int
    mean_cfu_per_ml: float
    sd_cfu_per_ml: float
    cv_percent: float


def _positive_number(value: float, field_name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise CFUCalculationError(f"{field_name} must be a number.") from exc
    if not math.isfinite(number) or number <= 0:
        raise CFUCalculationError(f"{field_name} must be greater than 0.")
    return number


def _colony_count(value: int | float | str) -> int:
    try:
        colonies_float = float(value)
    except (TypeError, ValueError) as exc:
        raise CFUCalculationError("Colony count must be an integer.") from exc
    if not math.isfinite(colonies_float):
        raise CFUCalculationError("Colony count must be finite.")
    if colonies_float < 0:
        raise CFUCalculationError("Colony count cannot be negative.")
    if not colonies_float.is_integer():
        raise CFUCalculationError("Colony count must be an integer.")
    return int(colonies_float)


def classify_colony_count(colonies: int) -> str:
    """Return a user-facing warning for a colony count."""

    count = _colony_count(colonies)
    if count < LOW_COUNT_THRESHOLD:
        return "Warning: colony count is below the common countable range (<30)."
    if count > HIGH_COUNT_THRESHOLD:
        return "Warning: colony count is above the common countable range (>300)."
    return "OK"


def calculate_cfu_per_ml(
    colonies: int,
    dilution_factor: float,
    plated_volume_ml: float,
    sample_id: str = "Sample",
) -> CFUPlateResult:
    """Calculate CFU/mL for one plate.

    Formula: CFU/mL = colony count x dilution factor / plated volume in mL.
    """

    count = _colony_count(colonies)
    dilution = _positive_number(dilution_factor, "Dilution factor")
    volume = _positive_number(plated_volume_ml, "Plated volume")
    cfu = count * dilution / volume
    return CFUPlateResult(
        sample_id=str(sample_id).strip() or "Sample",
        dilution_factor=dilution,
        plated_volume_ml=volume,
        colonies=count,
        cfu_per_ml=cfu,
        warning=classify_colony_count(count),
    )


def summarize_cfu_values(sample_id: str, cfu_values: Iterable[float]) -> CFUSummary:
    """Calculate mean, sample SD, and CV percent for several plates."""

    values = [float(value) for value in cfu_values]
    if not values:
        raise CFUCalculationError("At least one CFU value is required.")
    if any((not math.isfinite(value) or value < 0) for value in values):
        raise CFUCalculationError("CFU values must be finite and non-negative.")

    mean_value = statistics.mean(values)
    sd_value = statistics.stdev(values) if len(values) > 1 else 0.0
    cv = (sd_value / mean_value * 100) if mean_value else 0.0
    return CFUSummary(
        sample_id=str(sample_id).strip() or "Sample",
        plate_count=len(values),
        mean_cfu_per_ml=mean_value,
        sd_cfu_per_ml=sd_value,
        cv_percent=cv,
    )


def calculate_plate_results(records: Iterable[dict[str, object]]) -> list[CFUPlateResult]:
    """Calculate CFU/mL for a table of plate records."""

    results: list[CFUPlateResult] = []
    for record in records:
        results.append(
            calculate_cfu_per_ml(
                colonies=record.get("colonies", 0),
                dilution_factor=record.get("dilution_factor", 0),
                plated_volume_ml=record.get("plated_volume_ml", 0),
                sample_id=str(record.get("sample_id", "Sample")),
            )
        )
    return results


def summarize_by_sample(results: Iterable[CFUPlateResult]) -> list[CFUSummary]:
    """Group plate results by sample and summarize each group."""

    grouped: dict[str, list[float]] = {}
    for result in results:
        grouped.setdefault(result.sample_id, []).append(result.cfu_per_ml)
    return [summarize_cfu_values(sample_id, values) for sample_id, values in grouped.items()]
