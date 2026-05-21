"""Gel electrophoresis lane map planning helpers."""

from __future__ import annotations

from dataclasses import dataclass
import math


class LaneMapError(ValueError):
    """Raised when gel lane map inputs are invalid."""


@dataclass(frozen=True)
class LaneMapRequest:
    lane_count: int
    sample_prefix: str
    sample_count: int
    marker_lane_count: int
    positive_control_count: int
    negative_control_count: int
    expected_size_bp: int | str
    notes: str


def _positive_integer(value: int | float | str, field_name: str) -> int:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise LaneMapError(f"{field_name} must be a positive integer.") from exc
    if not math.isfinite(number) or number <= 0 or not number.is_integer():
        raise LaneMapError(f"{field_name} must be a positive integer.")
    return int(number)


def _non_negative_integer(value: int | float | str, field_name: str) -> int:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise LaneMapError(f"{field_name} must be a non-negative integer.") from exc
    if not math.isfinite(number) or number < 0 or not number.is_integer():
        raise LaneMapError(f"{field_name} must be a non-negative integer.")
    return int(number)


def _optional_positive_size(value: int | float | str | None) -> int | str:
    text = "" if value is None else str(value).strip()
    if not text:
        return ""
    return _positive_integer(text, "Expected size bp")


def _row_note(default_note: str, user_note: str) -> str:
    return user_note if user_note else default_note


def create_lane_map(
    lane_count: int | float | str,
    sample_prefix: str,
    sample_count: int | float | str,
    marker_lane_count: int | float | str = 1,
    positive_control_count: int | float | str = 1,
    negative_control_count: int | float | str = 1,
    expected_size_bp: int | float | str | None = "",
    notes: str = "",
) -> list[dict[str, int | str]]:
    """Create a simple row-ordered gel lane map.

    Fill order is Marker/Ladder, Positive Control, Negative Control, then
    samples. Lanes are assigned from 1 through ``lane_count``.
    """

    prefix = str(sample_prefix).strip()
    if not prefix:
        raise LaneMapError("Sample prefix is required.")

    request = LaneMapRequest(
        lane_count=_positive_integer(lane_count, "Lane count"),
        sample_prefix=prefix,
        sample_count=_positive_integer(sample_count, "Sample count"),
        marker_lane_count=_non_negative_integer(marker_lane_count, "Marker lane count"),
        positive_control_count=_non_negative_integer(positive_control_count, "Positive control count"),
        negative_control_count=_non_negative_integer(negative_control_count, "Negative control count"),
        expected_size_bp=_optional_positive_size(expected_size_bp),
        notes=str(notes).strip(),
    )

    entries: list[dict[str, int | str]] = []
    for index in range(1, request.marker_lane_count + 1):
        entries.append(
            {
                "sample_id": f"Marker / Ladder {index}",
                "role": "Marker / Ladder",
                "expected_size_bp": "",
                "notes": _row_note("Marker / Ladder", request.notes),
            }
        )
    for index in range(1, request.positive_control_count + 1):
        entries.append(
            {
                "sample_id": f"Positive Control {index}",
                "role": "Positive Control",
                "expected_size_bp": request.expected_size_bp,
                "notes": request.notes,
            }
        )
    for index in range(1, request.negative_control_count + 1):
        entries.append(
            {
                "sample_id": f"Negative Control {index}",
                "role": "Negative Control",
                "expected_size_bp": "",
                "notes": request.notes,
            }
        )

    for sample_index in range(1, request.sample_count + 1):
        entries.append(
            {
                "sample_id": f"{request.sample_prefix}{sample_index}",
                "role": "Sample",
                "expected_size_bp": request.expected_size_bp,
                "notes": request.notes,
            }
        )

    if len(entries) > request.lane_count:
        raise LaneMapError(
            f"Lane map requires {len(entries)} lanes, exceeding the {request.lane_count}-lane capacity."
        )

    return [{"lane": index, **entry} for index, entry in enumerate(entries, start=1)]
