"""Local primer and DNA sequence helper calculations."""

from __future__ import annotations

from dataclasses import dataclass
import math


class PrimerDNAError(ValueError):
    """Raised when primer/DNA helper inputs are invalid."""


WARNING_GC_LOW = "gc_low"
WARNING_GC_HIGH = "gc_high"
WARNING_LENGTH_SHORT = "length_short"
WARNING_LENGTH_LONG = "length_long"
WARNING_CONTAINS_N = "contains_n"
WARNING_TM_DIFFERENCE_HIGH = "tm_difference_high"

ALLOWED_BASES = set("ATGCN")
COMPLEMENT_TABLE = str.maketrans("ATGCN", "TACGN")


@dataclass(frozen=True)
class PrimerAnalysis:
    sequence: str
    length: int
    gc_percent: float
    at_percent: float
    reverse_complement: str
    tm_c: float
    warnings: list[str]


@dataclass(frozen=True)
class PrimerPairAnalysis:
    forward: PrimerAnalysis
    reverse: PrimerAnalysis | None
    pair_warnings: list[str]


@dataclass(frozen=True)
class PrimerDilutionResult:
    stock_concentration: float
    target_concentration: float
    final_volume: float
    stock_volume: float
    diluent_volume: float


def clean_sequence(sequence: str, field_name: str = "Sequence") -> str:
    """Remove whitespace and validate a DNA sequence containing A/T/G/C/N only."""

    cleaned = "".join(str(sequence).split()).upper()
    if not cleaned:
        raise PrimerDNAError(f"{field_name} is required.")
    invalid = sorted(set(cleaned) - ALLOWED_BASES)
    if invalid:
        raise PrimerDNAError("Sequence may contain only A/T/G/C/N.")
    return cleaned


def reverse_complement(sequence: str) -> str:
    """Return the reverse complement for a validated sequence."""

    cleaned = clean_sequence(sequence)
    return cleaned.translate(COMPLEMENT_TABLE)[::-1]


def gc_percent(sequence: str) -> float:
    cleaned = clean_sequence(sequence)
    return (cleaned.count("G") + cleaned.count("C")) / len(cleaned) * 100.0


def at_percent(sequence: str) -> float:
    cleaned = clean_sequence(sequence)
    return (cleaned.count("A") + cleaned.count("T")) / len(cleaned) * 100.0


def simple_tm(sequence: str) -> float:
    """Return a simple primer Tm estimate in Celsius."""

    cleaned = clean_sequence(sequence)
    gc_count = cleaned.count("G") + cleaned.count("C")
    at_count = cleaned.count("A") + cleaned.count("T")
    if len(cleaned) < 14:
        return float(2 * at_count + 4 * gc_count)
    return float(64.9 + 41 * (gc_count - 16.4) / len(cleaned))


def analyze_primer(sequence: str, field_name: str = "Primer sequence") -> PrimerAnalysis:
    """Analyze one primer sequence."""

    cleaned = clean_sequence(sequence, field_name)
    length = len(cleaned)
    gc_value = gc_percent(cleaned)
    at_value = at_percent(cleaned)
    warnings: list[str] = []
    if gc_value < 40.0:
        warnings.append(WARNING_GC_LOW)
    if gc_value > 60.0:
        warnings.append(WARNING_GC_HIGH)
    if length < 18:
        warnings.append(WARNING_LENGTH_SHORT)
    if length > 30:
        warnings.append(WARNING_LENGTH_LONG)
    if "N" in cleaned:
        warnings.append(WARNING_CONTAINS_N)

    return PrimerAnalysis(
        sequence=cleaned,
        length=length,
        gc_percent=round(gc_value, 2),
        at_percent=round(at_value, 2),
        reverse_complement=reverse_complement(cleaned),
        tm_c=round(simple_tm(cleaned), 2),
        warnings=warnings,
    )


def analyze_primer_pair(forward_sequence: str, reverse_sequence: str = "") -> PrimerPairAnalysis:
    """Analyze a forward primer and optional reverse primer."""

    forward = analyze_primer(forward_sequence, "Forward primer")
    reverse = analyze_primer(reverse_sequence, "Reverse primer") if str(reverse_sequence).strip() else None
    pair_warnings: list[str] = []
    if reverse is not None and abs(forward.tm_c - reverse.tm_c) > 5.0:
        pair_warnings.append(WARNING_TM_DIFFERENCE_HIGH)
    return PrimerPairAnalysis(forward=forward, reverse=reverse, pair_warnings=pair_warnings)


def _positive_number(value: int | float | str, field_name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise PrimerDNAError(f"{field_name} must be a valid number.") from exc
    if not math.isfinite(number):
        raise PrimerDNAError(f"{field_name} must be a valid number.")
    if number <= 0:
        raise PrimerDNAError(f"{field_name} must be greater than 0.")
    return number


def calculate_primer_dilution(
    stock_concentration: int | float | str,
    target_concentration: int | float | str,
    final_volume: int | float | str,
) -> PrimerDilutionResult:
    """Calculate stock and diluent volumes for primer working solution."""

    stock = _positive_number(stock_concentration, "Stock concentration")
    target = _positive_number(target_concentration, "Target working concentration")
    volume = _positive_number(final_volume, "Final volume")
    if target > stock:
        raise PrimerDNAError("Target working concentration cannot exceed stock concentration.")

    stock_volume = target * volume / stock
    diluent_volume = volume - stock_volume
    return PrimerDilutionResult(
        stock_concentration=stock,
        target_concentration=target,
        final_volume=volume,
        stock_volume=round(stock_volume, 6),
        diluent_volume=round(diluent_volume, 6),
    )


def primer_analysis_rows(pair: PrimerPairAnalysis) -> list[dict[str, object]]:
    """Serialize primer analysis results for Excel/history."""

    rows: list[dict[str, object]] = []
    for primer_name, analysis in (("forward primer", pair.forward), ("reverse primer", pair.reverse)):
        if analysis is None:
            continue
        rows.append(
            {
                "result_type": "primer_analysis",
                "primer": primer_name,
                "sequence": analysis.sequence,
                "length_bp": analysis.length,
                "GC%": analysis.gc_percent,
                "AT%": analysis.at_percent,
                "Tm_C": analysis.tm_c,
                "reverse_complement": analysis.reverse_complement,
                "warnings": "; ".join(analysis.warnings),
            }
        )
    if pair.pair_warnings:
        rows.append(
            {
                "result_type": "primer_pair_warning",
                "primer": "primer pair",
                "warnings": "; ".join(pair.pair_warnings),
            }
        )
    return rows


def dilution_result_row(result: PrimerDilutionResult) -> dict[str, object]:
    """Serialize primer dilution result for Excel/history."""

    return {
        "result_type": "primer_dilution",
        "stock_concentration": result.stock_concentration,
        "target_working_concentration": result.target_concentration,
        "final_volume": result.final_volume,
        "stock_volume": result.stock_volume,
        "diluent_volume": result.diluent_volume,
    }
