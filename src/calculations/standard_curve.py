"""Standard curve linear regression and prediction helpers."""

from __future__ import annotations

from dataclasses import dataclass
import math
import os
from pathlib import Path
from typing import Iterable


class StandardCurveError(ValueError):
    """Raised when a standard curve input is invalid."""


@dataclass(frozen=True)
class StandardCurveResult:
    slope: float
    intercept: float
    r_squared: float
    n_points: int
    warning: str = ""


def _numeric_list(values: Iterable[float], field_name: str) -> list[float]:
    converted: list[float] = []
    for value in values:
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise StandardCurveError(f"{field_name} contains a non-numeric value.") from exc
        if not math.isfinite(number):
            raise StandardCurveError(f"{field_name} contains a non-finite value.")
        converted.append(number)
    return converted


def linear_regression(concentrations: Iterable[float], absorbances: Iterable[float]) -> StandardCurveResult:
    """Fit y = slope*x + intercept and return slope, intercept, and R-squared."""

    x_values = _numeric_list(concentrations, "Concentrations")
    y_values = _numeric_list(absorbances, "Absorbances")

    if len(x_values) != len(y_values):
        raise StandardCurveError("Concentration and absorbance lists must have the same length.")
    if len(x_values) < 2:
        raise StandardCurveError("At least two standard points are required.")

    x_mean = sum(x_values) / len(x_values)
    y_mean = sum(y_values) / len(y_values)
    ss_xx = sum((x - x_mean) ** 2 for x in x_values)
    if ss_xx == 0:
        raise StandardCurveError("Standard concentrations must not all be identical.")

    ss_xy = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_values, y_values, strict=True))
    slope = ss_xy / ss_xx
    intercept = y_mean - slope * x_mean

    predictions = [slope * x + intercept for x in x_values]
    ss_res = sum((y - y_hat) ** 2 for y, y_hat in zip(y_values, predictions, strict=True))
    ss_tot = sum((y - y_mean) ** 2 for y in y_values)
    if ss_tot == 0:
        r_squared = 1.0 if ss_res == 0 else 0.0
    else:
        r_squared = 1 - ss_res / ss_tot

    warning = "Warning: R² is below 0.98; review standard points and fit quality." if r_squared < 0.98 else ""
    return StandardCurveResult(
        slope=slope,
        intercept=intercept,
        r_squared=r_squared,
        n_points=len(x_values),
        warning=warning,
    )


def _finite_number(value: object, field_name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise StandardCurveError(f"{field_name} must be numeric.") from exc
    if not math.isfinite(number):
        raise StandardCurveError(f"{field_name} must be finite.")
    return number


def predict_concentration(absorbance: float, slope: float, intercept: float) -> float:
    """Back-calculate sample concentration from absorbance."""

    absorbance_value = _finite_number(absorbance, "Absorbance")
    slope_value = _finite_number(slope, "Slope")
    intercept_value = _finite_number(intercept, "Intercept")
    if slope_value == 0:
        raise StandardCurveError("Slope cannot be zero when predicting concentration.")
    return (absorbance_value - intercept_value) / slope_value


def predict_unknowns(
    unknown_absorbances: Iterable[dict[str, object]],
    regression: StandardCurveResult,
    standard_concentrations: Iterable[float] | None = None,
) -> list[dict[str, float | str]]:
    """Predict concentrations for unknown samples."""

    standard_range: tuple[float, float] | None = None
    if standard_concentrations is not None:
        concentration_values = _numeric_list(standard_concentrations, "Standard concentrations")
        if concentration_values:
            standard_range = (min(concentration_values), max(concentration_values))

    rows: list[dict[str, float | str]] = []
    for index, row in enumerate(unknown_absorbances, start=1):
        sample_id = str(row.get("sample_id", f"Unknown {index}")).strip() or f"Unknown {index}"
        absorbance = _finite_number(row.get("absorbance", 0), "Unknown absorbance")
        concentration = predict_concentration(absorbance, regression.slope, regression.intercept)
        status = "Not checked"
        warning = ""
        if standard_range:
            low, high = standard_range
            if concentration < low or concentration > high:
                status = "Out of standard range"
                warning = f"Predicted concentration is outside the standard range ({low:g} to {high:g})."
            else:
                status = "In range"
        rows.append(
            {
                "sample_id": sample_id,
                "absorbance": absorbance,
                "predicted_concentration": concentration,
                "status": status,
                "warning": warning,
            }
        )
    return rows


def generate_standard_curve_plot(
    concentrations: Iterable[float],
    absorbances: Iterable[float],
    regression: StandardCurveResult,
    output_path: str | Path,
    unknowns: Iterable[dict[str, object]] | None = None,
) -> Path:
    """Save a standard curve plot as PNG and return the path."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    if "MPLCONFIGDIR" not in os.environ:
        matplotlib_cache = output.parent / "matplotlib_cache"
        matplotlib_cache.mkdir(parents=True, exist_ok=True)
        os.environ["MPLCONFIGDIR"] = str(matplotlib_cache)

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    x_values = _numeric_list(concentrations, "Concentrations")
    y_values = _numeric_list(absorbances, "Absorbances")

    x_min = min(x_values)
    x_max = max(x_values)
    margin = (x_max - x_min) * 0.08 if x_max != x_min else 1
    line_x = [x_min - margin, x_max + margin]
    line_y = [regression.slope * x + regression.intercept for x in line_x]

    fig, ax = plt.subplots(figsize=(6.4, 4.4), dpi=160)
    ax.scatter(x_values, y_values, color="#0f766e", label="Standards")
    ax.plot(line_x, line_y, color="#1d4ed8", label="Linear fit")

    if unknowns:
        unknown_rows = list(unknowns)
        ux = [float(row["predicted_concentration"]) for row in unknown_rows]
        uy = [float(row["absorbance"]) for row in unknown_rows]
        ax.scatter(ux, uy, marker="x", color="#b45309", label="Unknowns")

    ax.set_xlabel("Concentration")
    ax.set_ylabel("Absorbance")
    ax.set_title("Standard Curve")
    ax.grid(True, alpha=0.25)
    ax.legend()
    ax.text(
        0.03,
        0.97,
        f"y = {regression.slope:.5g}x + {regression.intercept:.5g}\nR² = {regression.r_squared:.5f}",
        transform=ax.transAxes,
        va="top",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "#d1d5db"},
    )
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)
    return output
