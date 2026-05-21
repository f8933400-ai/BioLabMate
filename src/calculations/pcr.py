"""PCR master mix calculation helpers."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Mapping


class PCRCalculationError(ValueError):
    """Raised when PCR master mix inputs are invalid."""


COMPONENT_ORDER = [
    "buffer",
    "dntp",
    "forward_primer",
    "reverse_primer",
    "polymerase",
    "template",
    "water",
]


@dataclass(frozen=True)
class PCRMasterMixResult:
    sample_count: int
    replicates: int
    reaction_count: int
    reaction_volume_ul: float
    overage_percent: float
    effective_reaction_count: float
    per_reaction_volumes: dict[str, float]
    total_volumes: dict[str, float]
    total_volume_ul: float


def _positive_integer(value: int | float | str, field_name: str) -> int:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise PCRCalculationError(f"{field_name} must be a positive integer.") from exc
    if not math.isfinite(number) or number <= 0 or not number.is_integer():
        raise PCRCalculationError(f"{field_name} must be a positive integer.")
    return int(number)


def _positive_number(value: int | float | str, field_name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise PCRCalculationError(f"{field_name} must be a positive number.") from exc
    if not math.isfinite(number) or number <= 0:
        raise PCRCalculationError(f"{field_name} must be a positive number.")
    return number


def _non_negative_number(value: int | float | str, field_name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise PCRCalculationError(f"{field_name} must be non-negative.") from exc
    if not math.isfinite(number) or number < 0:
        raise PCRCalculationError(f"{field_name} must be non-negative.")
    return number


def calculate_pcr_master_mix(
    sample_count: int | float | str,
    replicates: int | float | str,
    reaction_volume_ul: int | float | str,
    overage_percent: int | float | str,
    component_volumes_ul: Mapping[str, int | float | str],
) -> PCRMasterMixResult:
    """Calculate per-reaction PCR setup and total master mix volumes.

    Component volumes are per reaction in microliters. Water is calculated from
    the remaining reaction volume. Total volumes include the requested overage.
    """

    samples = _positive_integer(sample_count, "Sample count")
    repeat_count = _positive_integer(replicates, "Replicates")
    reaction_volume = _positive_number(reaction_volume_ul, "Reaction volume")
    overage = _non_negative_number(overage_percent, "Overage percent")

    per_reaction = {
        "buffer": _non_negative_number(component_volumes_ul.get("buffer", 0), "Buffer volume"),
        "dntp": _non_negative_number(component_volumes_ul.get("dntp", 0), "dNTP volume"),
        "forward_primer": _non_negative_number(
            component_volumes_ul.get("forward_primer", 0),
            "Forward primer volume",
        ),
        "reverse_primer": _non_negative_number(
            component_volumes_ul.get("reverse_primer", 0),
            "Reverse primer volume",
        ),
        "polymerase": _non_negative_number(component_volumes_ul.get("polymerase", 0), "Polymerase volume"),
        "template": _non_negative_number(component_volumes_ul.get("template", 0), "Template volume"),
    }
    water = reaction_volume - sum(per_reaction.values())
    if water < 0:
        raise PCRCalculationError("Water volume is negative. Component volumes exceed reaction volume.")

    per_reaction["water"] = water
    reaction_count = samples * repeat_count
    effective_reactions = reaction_count * (1 + overage / 100)
    total_volumes = {component: per_reaction[component] * effective_reactions for component in COMPONENT_ORDER}

    return PCRMasterMixResult(
        sample_count=samples,
        replicates=repeat_count,
        reaction_count=reaction_count,
        reaction_volume_ul=reaction_volume,
        overage_percent=overage,
        effective_reaction_count=effective_reactions,
        per_reaction_volumes=per_reaction,
        total_volumes=total_volumes,
        total_volume_ul=sum(total_volumes.values()),
    )


def pcr_result_rows(result: PCRMasterMixResult) -> list[dict[str, float | str]]:
    """Return result rows suitable for display or Excel export."""

    rows: list[dict[str, float | str]] = []
    for component in COMPONENT_ORDER:
        rows.append(
            {
                "component": component,
                "per_reaction_ul": result.per_reaction_volumes[component],
                "total_ul": result.total_volumes[component],
            }
        )
    rows.append({"component": "total", "per_reaction_ul": result.reaction_volume_ul, "total_ul": result.total_volume_ul})
    return rows
