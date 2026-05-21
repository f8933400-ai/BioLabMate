"""96-well plate map planning helpers."""

from __future__ import annotations

from dataclasses import dataclass
import math


class PlateMapError(ValueError):
    """Raised when plate map inputs are invalid."""


ROWS = tuple("ABCDEFGH")
COLUMNS = tuple(range(1, 13))
MAX_WELLS = len(ROWS) * len(COLUMNS)


@dataclass(frozen=True)
class PlateMapRequest:
    sample_prefix: str
    sample_count: int
    replicates: int
    blank_count: int
    positive_control_count: int
    negative_control_count: int


def _positive_integer(value: int | float | str, field_name: str) -> int:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise PlateMapError(f"{field_name} must be a positive integer.") from exc
    if not math.isfinite(number) or number <= 0 or not number.is_integer():
        raise PlateMapError(f"{field_name} must be a positive integer.")
    return int(number)


def _non_negative_integer(value: int | float | str, field_name: str) -> int:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise PlateMapError(f"{field_name} must be a non-negative integer.") from exc
    if not math.isfinite(number) or number < 0 or not number.is_integer():
        raise PlateMapError(f"{field_name} must be a non-negative integer.")
    return int(number)


def _well_names() -> list[str]:
    return [f"{row}{column}" for row in ROWS for column in COLUMNS]


def create_plate_map(
    sample_prefix: str,
    sample_count: int | float | str,
    replicates: int | float | str,
    blank_count: int | float | str = 0,
    positive_control_count: int | float | str = 0,
    negative_control_count: int | float | str = 0,
) -> list[dict[str, int | str]]:
    """Create a row-major 96-well plate map.

    Fill order is Blank, Positive Control, Negative Control, then sample
    replicates. Wells are assigned from A1 to H12.
    """

    prefix = str(sample_prefix).strip()
    if not prefix:
        raise PlateMapError("Sample prefix is required.")

    request = PlateMapRequest(
        sample_prefix=prefix,
        sample_count=_positive_integer(sample_count, "Sample count"),
        replicates=_positive_integer(replicates, "Replicates"),
        blank_count=_non_negative_integer(blank_count, "Blank count"),
        positive_control_count=_non_negative_integer(positive_control_count, "Positive control count"),
        negative_control_count=_non_negative_integer(negative_control_count, "Negative control count"),
    )

    entries: list[dict[str, int | str]] = []
    for index in range(1, request.blank_count + 1):
        entries.append({"sample_id": f"Blank {index}", "role": "Blank", "replicate": index})
    for index in range(1, request.positive_control_count + 1):
        entries.append({"sample_id": f"Positive Control {index}", "role": "Positive Control", "replicate": index})
    for index in range(1, request.negative_control_count + 1):
        entries.append({"sample_id": f"Negative Control {index}", "role": "Negative Control", "replicate": index})

    for sample_index in range(1, request.sample_count + 1):
        sample_id = f"{request.sample_prefix}{sample_index}"
        for replicate in range(1, request.replicates + 1):
            entries.append({"sample_id": sample_id, "role": "Sample", "replicate": replicate})

    if len(entries) > MAX_WELLS:
        raise PlateMapError(f"Plate map requires {len(entries)} wells, exceeding the 96-well capacity.")

    wells = _well_names()
    return [{"well": wells[index], **entry} for index, entry in enumerate(entries)]
