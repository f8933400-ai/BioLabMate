"""Traditional image-processing helpers for colony counting."""

from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path
from typing import Iterable

import cv2
import numpy as np
from scipy import ndimage as ndi
from skimage import filters, measure, morphology, segmentation
from skimage.feature import peak_local_max


class ColonyCounterError(ValueError):
    """Raised when colony counter inputs are invalid."""


@dataclass(frozen=True)
class DetectionSettings:
    threshold_method: str = "otsu"
    polarity: str = "dark_on_light"
    blur_method: str = "median"
    blur_kernel_size: int = 5
    manual_threshold: int = 128
    adaptive_block_size: int = 51
    adaptive_offset: float = 0.0
    min_area: float = 20.0
    max_area: float = 5000.0
    min_circularity: float = 0.35
    use_watershed: bool = False


@dataclass(frozen=True)
class DetectionResult:
    auto_count: int
    colonies: list[dict[str, float | int]]
    mask: np.ndarray
    glare_mask: np.ndarray
    overlay: np.ndarray
    glare_area_percent: float
    artifact_area_percent: float
    image_quality_flag: str
    warnings: list[str]
    settings: DetectionSettings


def load_image(path: str | Path) -> np.ndarray:
    """Load an image path as RGB."""

    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        raise ColonyCounterError("Image could not be loaded. Please choose a JPG or PNG file.")
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def _ensure_image(image: np.ndarray) -> np.ndarray:
    array = np.asarray(image)
    if array.ndim not in (2, 3):
        raise ColonyCounterError("Image must be a grayscale or RGB array.")
    if array.size == 0:
        raise ColonyCounterError("Image is empty.")
    if array.dtype != np.uint8:
        array = np.clip(array, 0, 255).astype(np.uint8)
    return array


def _finite_float(value: int | float | str, field_name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ColonyCounterError(f"{field_name} must be a valid number.") from exc
    if not math.isfinite(number):
        raise ColonyCounterError(f"{field_name} must be finite.")
    return number


def _integer_value(value: int | float | str, field_name: str, minimum: int = 0) -> int:
    number = _finite_float(value, field_name)
    if not number.is_integer():
        raise ColonyCounterError(f"{field_name} must be an integer.")
    integer = int(number)
    if integer < minimum:
        raise ColonyCounterError(f"{field_name} must be at least {minimum}.")
    return integer


def _validate_settings(settings: DetectionSettings) -> DetectionSettings:
    if settings.threshold_method not in {"otsu", "adaptive", "manual"}:
        raise ColonyCounterError("Threshold method must be otsu, adaptive, or manual.")
    if settings.polarity not in {"dark_on_light", "light_on_dark"}:
        raise ColonyCounterError("Colony polarity must be dark_on_light or light_on_dark.")
    if settings.blur_method not in {"median", "gaussian", "none"}:
        raise ColonyCounterError("Blur method must be median, gaussian, or none.")
    _integer_value(settings.blur_kernel_size, "Blur kernel size", minimum=1)
    manual_threshold = _integer_value(settings.manual_threshold, "Manual threshold", minimum=0)
    if manual_threshold > 255:
        raise ColonyCounterError("Manual threshold must be between 0 and 255.")
    _integer_value(settings.adaptive_block_size, "Adaptive block size", minimum=3)
    min_area = _finite_float(settings.min_area, "Minimum area")
    max_area = _finite_float(settings.max_area, "Maximum area")
    min_circularity = _finite_float(settings.min_circularity, "Minimum circularity")
    if min_area <= 0:
        raise ColonyCounterError("Minimum area must be greater than 0.")
    if max_area < min_area:
        raise ColonyCounterError("Maximum area must be greater than or equal to minimum area.")
    if min_circularity < 0:
        raise ColonyCounterError("Minimum circularity cannot be negative.")
    return settings


def _to_gray(image: np.ndarray) -> np.ndarray:
    if image.ndim == 2:
        return image
    return cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)


def _blur(gray: np.ndarray, settings: DetectionSettings) -> np.ndarray:
    kernel = max(1, int(settings.blur_kernel_size))
    if kernel % 2 == 0:
        kernel += 1
    if settings.blur_method == "gaussian":
        return cv2.GaussianBlur(gray, (kernel, kernel), 0)
    if settings.blur_method == "none":
        return gray
    return cv2.medianBlur(gray, kernel)


def _threshold(gray: np.ndarray, settings: DetectionSettings) -> np.ndarray:
    if settings.threshold_method == "manual":
        threshold = float(settings.manual_threshold)
        mask = gray <= threshold if settings.polarity == "dark_on_light" else gray >= threshold
    elif settings.threshold_method == "adaptive":
        block_size = max(3, int(settings.adaptive_block_size))
        if block_size % 2 == 0:
            block_size += 1
        adaptive = filters.threshold_local(gray, block_size=block_size, offset=float(settings.adaptive_offset))
        mask = gray <= adaptive if settings.polarity == "dark_on_light" else gray >= adaptive
    else:
        threshold = float(filters.threshold_otsu(gray))
        mask = gray <= threshold if settings.polarity == "dark_on_light" else gray >= threshold
    return mask.astype(bool)


def detect_glare_mask(image: np.ndarray) -> tuple[np.ndarray, float, float, str, list[str]]:
    """Detect likely glare/water-drop artifacts from HSV high-value low-saturation areas."""

    rgb = _ensure_image(image)
    if rgb.ndim == 2:
        rgb = cv2.cvtColor(rgb, cv2.COLOR_GRAY2RGB)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    saturation = hsv[:, :, 1]
    value = hsv[:, :, 2]
    glare = (value >= 245) & (saturation <= 35)
    glare = morphology.closing(glare, morphology.disk(3))
    glare = morphology.dilation(glare, morphology.disk(3))
    glare_area_percent = float(glare.mean() * 100.0)
    artifact_area_percent = glare_area_percent

    warnings: list[str] = []
    if artifact_area_percent > 15.0:
        quality = "Poor"
        warnings.append(
            "Artifact area is above 15%. Use manual review or retake the image; blocked colonies are not recovered."
        )
    elif artifact_area_percent > 8.0:
        quality = "Moderate"
        warnings.append(
            "Artifact area is above 8%. Review glare or droplets manually before using the count."
        )
    else:
        quality = "Good"
    return glare.astype(bool), glare_area_percent, artifact_area_percent, quality, warnings


def _circularity(area: float, perimeter: float) -> float:
    if perimeter <= 0:
        return 1.0 if area > 0 else 0.0
    return float(4.0 * math.pi * area / (perimeter * perimeter))


def _label_mask(mask: np.ndarray, use_watershed: bool) -> np.ndarray:
    cleaned = morphology.remove_small_holes(mask, max_size=16)
    cleaned = morphology.opening(cleaned, morphology.disk(1))
    if not use_watershed:
        return measure.label(cleaned)

    distance = ndi.distance_transform_edt(cleaned)
    coordinates = peak_local_max(distance, labels=cleaned, min_distance=5, exclude_border=False)
    markers = np.zeros(distance.shape, dtype=np.int32)
    for index, (row, column) in enumerate(coordinates, start=1):
        markers[row, column] = index
    if not coordinates.size:
        return measure.label(cleaned)
    markers = ndi.label(markers > 0)[0]
    return segmentation.watershed(-distance, markers, mask=cleaned)


def _make_overlay(image: np.ndarray, colonies: list[dict[str, float | int]], glare_mask: np.ndarray) -> np.ndarray:
    if image.ndim == 2:
        overlay = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    else:
        overlay = image.copy()
    overlay[glare_mask] = np.array([255, 220, 0], dtype=np.uint8)
    for colony in colonies:
        center = (int(round(float(colony["centroid_x"]))), int(round(float(colony["centroid_y"]))))
        radius = max(4, int(round(float(colony["equivalent_diameter"]) / 2.0)))
        cv2.circle(overlay, center, radius, (255, 0, 0), 2)
        cv2.putText(
            overlay,
            str(int(colony["colony_id"])),
            (center[0] + 3, center[1] - 3),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (255, 0, 0),
            1,
            cv2.LINE_AA,
        )
    return overlay


def detect_colonies(image: np.ndarray, settings: DetectionSettings | None = None) -> DetectionResult:
    """Detect candidate colonies using classical thresholding and region filtering."""

    config = _validate_settings(settings or DetectionSettings())
    rgb = _ensure_image(image)
    gray = _blur(_to_gray(rgb), config)
    glare_mask, glare_percent, artifact_percent, quality, warnings = detect_glare_mask(rgb)
    mask = _threshold(gray, config)
    mask = mask & ~glare_mask
    labels = _label_mask(mask, config.use_watershed)

    colonies: list[dict[str, float | int]] = []
    for region in measure.regionprops(labels):
        area = float(region.area)
        if area < float(config.min_area) or area > float(config.max_area):
            continue
        circularity = _circularity(area, float(region.perimeter))
        if circularity < float(config.min_circularity):
            continue
        centroid_y, centroid_x = region.centroid
        colonies.append(
            {
                "colony_id": len(colonies) + 1,
                "centroid_x": round(float(centroid_x), 2),
                "centroid_y": round(float(centroid_y), 2),
                "area": round(area, 2),
                "equivalent_diameter": round(float(region.equivalent_diameter_area), 2),
                "circularity": round(circularity, 3),
            }
        )

    overlay = _make_overlay(rgb, colonies, glare_mask)
    return DetectionResult(
        auto_count=len(colonies),
        colonies=colonies,
        mask=mask.astype(np.uint8) * 255,
        glare_mask=glare_mask.astype(np.uint8) * 255,
        overlay=overlay,
        glare_area_percent=round(glare_percent, 2),
        artifact_area_percent=round(artifact_percent, 2),
        image_quality_flag=quality,
        warnings=warnings,
        settings=config,
    )


def parse_removed_colony_ids(value: str | Iterable[int]) -> list[int]:
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        parts = [part.strip() for part in text.replace(";", ",").split(",")]
        try:
            ids = [int(part) for part in parts if part]
        except ValueError as exc:
            raise ColonyCounterError("Removed colony IDs must be integers separated by commas.") from exc
    else:
        ids = [int(item) for item in value]
    if any(item <= 0 for item in ids):
        raise ColonyCounterError("Removed colony IDs must be positive integers.")
    return sorted(set(ids))


def apply_manual_correction(
    auto_count: int,
    removed_colony_ids: str | Iterable[int] = "",
    manual_added_count: int | float | str = 0,
) -> dict[str, int | list[int]]:
    auto = _integer_value(auto_count, "Auto count", minimum=0)
    added = _integer_value(manual_added_count, "Manual added count", minimum=0)
    removed = parse_removed_colony_ids(removed_colony_ids)
    valid_removed = [colony_id for colony_id in removed if colony_id <= auto]
    corrected = max(0, auto - len(valid_removed) + added)
    return {
        "auto_count": auto,
        "manual_removed_count": len(valid_removed),
        "manual_added_count": added,
        "corrected_count": corrected,
        "removed_colony_ids": valid_removed,
    }


def calculate_cfu_ml(
    selected_count: int | float | str,
    dilution_factor: int | float | str,
    plated_volume_ml: int | float | str,
) -> dict[str, float | int | list[str]]:
    try:
        count = _integer_value(selected_count, "Selected count", minimum=0)
        dilution = float(dilution_factor)
        volume = float(plated_volume_ml)
    except (TypeError, ValueError) as exc:
        raise ColonyCounterError("Count, dilution factor, and plated volume must be valid numbers.") from exc
    if not math.isfinite(dilution) or dilution <= 0:
        raise ColonyCounterError("Dilution factor must be greater than 0.")
    if not math.isfinite(volume) or volume <= 0:
        raise ColonyCounterError("Plated volume must be greater than 0 mL.")

    warnings: list[str] = []
    if count < 30:
        warnings.append("Low count: below 30 colonies. Manual review recommended.")
    if count > 300:
        warnings.append("TNTC / crowded plate: above 300 colonies. Consider another dilution.")
    return {
        "selected_count": count,
        "dilution_factor": dilution,
        "plated_volume_ml": volume,
        "cfu_ml": count / volume * dilution,
        "warnings": warnings,
    }


def mask_to_rgb(mask: np.ndarray) -> np.ndarray:
    gray = _ensure_image(mask)
    if gray.ndim == 3:
        return gray
    return cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)
