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


ARTIFACT_RETAKE_WARNING = (
    "Artifact area is above 15%. Use manual review or retake the image; blocked colonies are not recovered."
)
ARTIFACT_REVIEW_WARNING = "Artifact area is above 8%. Review glare or droplets manually before using the count."
LOW_RESOLUTION_WARNING = (
    "Low image resolution: candidate colonies may be merged or missed. Use manual review or retake a sharper image."
)
LOW_CANDIDATE_COUNT_WARNING = (
    "Very few candidate colonies were detected. Review the overlay and add missed colonies manually if needed."
)
ROI_OUT_OF_BOUNDS_ERROR = "Manual ROI rectangle must stay within the image bounds."
ROI_TOO_SMALL_ERROR = "Manual ROI rectangle is too small. Increase width and height before detecting colonies."


@dataclass(frozen=True)
class DetectionSettings:
    threshold_method: str = "auto"
    polarity: str = "auto"
    blur_method: str = "median"
    blur_kernel_size: int = 5
    manual_threshold: int = 128
    adaptive_block_size: int = 51
    adaptive_offset: float = 0.0
    min_area: float = 8.0
    max_area: float = 5000.0
    min_circularity: float = 0.25
    use_watershed: bool = False
    roi_mode: str = "auto_plate_mask"
    roi_x: int = 0
    roi_y: int = 0
    roi_width: int = 0
    roi_height: int = 0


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
    if settings.threshold_method not in {"auto", "otsu", "adaptive", "manual"}:
        raise ColonyCounterError("Threshold method must be auto, otsu, adaptive, or manual.")
    if settings.polarity not in {"auto", "dark_on_light", "light_on_dark"}:
        raise ColonyCounterError("Colony polarity must be auto, dark_on_light, or light_on_dark.")
    if settings.blur_method not in {"median", "gaussian", "none"}:
        raise ColonyCounterError("Blur method must be median, gaussian, or none.")
    if settings.roi_mode not in {"full_image", "auto_plate_mask", "manual_rectangle"}:
        raise ColonyCounterError("ROI mode must be full_image, auto_plate_mask, or manual_rectangle.")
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
    _integer_value(settings.roi_x, "Manual ROI x", minimum=0)
    _integer_value(settings.roi_y, "Manual ROI y", minimum=0)
    if settings.roi_mode == "manual_rectangle":
        _integer_value(settings.roi_width, "Manual ROI width", minimum=1)
        _integer_value(settings.roi_height, "Manual ROI height", minimum=1)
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


def _threshold_single(gray: np.ndarray, settings: DetectionSettings, method: str, polarity: str) -> np.ndarray:
    if method == "manual":
        threshold = float(settings.manual_threshold)
        mask = gray <= threshold if polarity == "dark_on_light" else gray >= threshold
    elif method == "adaptive":
        block_size = max(3, int(settings.adaptive_block_size))
        if block_size % 2 == 0:
            block_size += 1
        adaptive = filters.threshold_local(gray, block_size=block_size, offset=float(settings.adaptive_offset))
        mask = gray <= adaptive if polarity == "dark_on_light" else gray >= adaptive
    else:
        threshold = float(filters.threshold_otsu(gray))
        mask = gray <= threshold if polarity == "dark_on_light" else gray >= threshold
    return mask.astype(bool)


def _threshold(gray: np.ndarray, settings: DetectionSettings) -> np.ndarray:
    method = "otsu" if settings.threshold_method == "auto" else settings.threshold_method
    polarity = "dark_on_light" if settings.polarity == "auto" else settings.polarity
    return _threshold_single(gray, settings, method, polarity)


def _detect_plate_mask(image: np.ndarray) -> np.ndarray:
    """Return a circular plate mask when a clear dish edge is visible."""

    gray = _to_gray(_ensure_image(image))
    height, width = gray.shape
    smaller_side = min(height, width)
    if smaller_side < 80:
        return np.ones((height, width), dtype=bool)

    blurred = cv2.medianBlur(gray, 5)
    min_radius = max(20, int(smaller_side * 0.25))
    max_radius = max(min_radius + 1, int(smaller_side * 0.58))
    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=max(40, int(smaller_side * 0.45)),
        param1=60,
        param2=24,
        minRadius=min_radius,
        maxRadius=max_radius,
    )
    if circles is None:
        return np.ones((height, width), dtype=bool)

    candidates: list[tuple[float, float, float]] = []
    margin = smaller_side * 0.08
    for x_coord, y_coord, radius in np.round(circles[0, :]).astype(float):
        if x_coord - radius < -margin or y_coord - radius < -margin:
            continue
        if x_coord + radius > width + margin or y_coord + radius > height + margin:
            continue
        candidates.append((x_coord, y_coord, radius))
    if not candidates:
        return np.ones((height, width), dtype=bool)

    x_coord, y_coord, radius = max(candidates, key=lambda item: item[2])
    mask = np.zeros((height, width), dtype=np.uint8)
    safe_radius = max(1, int(radius * 0.92))
    cv2.circle(mask, (int(x_coord), int(y_coord)), safe_radius, 1, -1)
    return mask.astype(bool)


def _roi_region(image: np.ndarray, settings: DetectionSettings) -> np.ndarray:
    """Return the region of interest that participates in colony detection."""

    height, width = _to_gray(image).shape
    if settings.roi_mode == "full_image":
        return np.ones((height, width), dtype=bool)
    if settings.roi_mode == "auto_plate_mask":
        return _detect_plate_mask(image)

    x_coord = int(settings.roi_x)
    y_coord = int(settings.roi_y)
    roi_width = int(settings.roi_width)
    roi_height = int(settings.roi_height)
    if roi_width < 10 or roi_height < 10 or roi_width * roi_height < 100:
        raise ColonyCounterError(ROI_TOO_SMALL_ERROR)
    if x_coord + roi_width > width or y_coord + roi_height > height:
        raise ColonyCounterError(ROI_OUT_OF_BOUNDS_ERROR)

    region = np.zeros((height, width), dtype=bool)
    region[y_coord : y_coord + roi_height, x_coord : x_coord + roi_width] = True
    return region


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
        warnings.append(ARTIFACT_RETAKE_WARNING)
    elif artifact_area_percent > 8.0:
        quality = "Moderate"
        warnings.append(ARTIFACT_REVIEW_WARNING)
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


def _colonies_from_labels(labels: np.ndarray, settings: DetectionSettings) -> list[dict[str, float | int]]:
    colonies: list[dict[str, float | int]] = []
    for region in measure.regionprops(labels):
        area = float(region.area)
        if area < float(settings.min_area) or area > float(settings.max_area):
            continue
        circularity = _circularity(area, float(region.perimeter))
        if circularity < float(settings.min_circularity):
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
    return colonies


def _candidate_score(
    colonies: list[dict[str, float | int]],
    mask: np.ndarray,
    candidate_region: np.ndarray,
    method: str,
) -> float:
    region_pixels = max(1, int(candidate_region.sum()))
    mask_fraction = float((mask & candidate_region).sum() / region_pixels)
    if not colonies:
        return -mask_fraction

    score = float(len(colonies))
    if method == "otsu" and len(colonies) >= 3 and mask_fraction <= 0.12:
        score += 4.0
    if mask_fraction > 0.12:
        score -= (mask_fraction - 0.12) * 100.0
    if mask_fraction < 0.0005:
        score -= 2.0
    return score


def _candidate_methods(settings: DetectionSettings) -> list[str]:
    if settings.threshold_method == "auto":
        return ["otsu", "adaptive"]
    return [settings.threshold_method]


def _candidate_polarities(settings: DetectionSettings) -> list[str]:
    if settings.polarity == "auto":
        return ["dark_on_light", "light_on_dark"]
    return [settings.polarity]


def _select_threshold_result(
    gray: np.ndarray,
    settings: DetectionSettings,
    candidate_region: np.ndarray,
) -> tuple[np.ndarray, list[dict[str, float | int]]]:
    best_mask: np.ndarray | None = None
    best_colonies: list[dict[str, float | int]] = []
    best_score = -math.inf

    for method in _candidate_methods(settings):
        for polarity in _candidate_polarities(settings):
            mask = _threshold_single(gray, settings, method, polarity) & candidate_region
            labels = _label_mask(mask, settings.use_watershed)
            colonies = _colonies_from_labels(labels, settings)
            score = _candidate_score(colonies, mask, candidate_region, method)
            if score > best_score:
                best_score = score
                best_mask = mask
                best_colonies = colonies

    if best_mask is None:
        best_mask = np.zeros_like(gray, dtype=bool)
    return best_mask, best_colonies


def _draw_roi_marker(overlay: np.ndarray, roi_region: np.ndarray) -> None:
    roi_uint8 = roi_region.astype(np.uint8) * 255
    contours, _hierarchy = cv2.findContours(roi_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        cv2.drawContours(overlay, contours, -1, (0, 180, 0), 2)
        return
    height, width = overlay.shape[:2]
    cv2.rectangle(overlay, (0, 0), (max(0, width - 1), max(0, height - 1)), (0, 180, 0), 2)


def _make_overlay(
    image: np.ndarray,
    colonies: list[dict[str, float | int]],
    glare_mask: np.ndarray,
    roi_region: np.ndarray,
) -> np.ndarray:
    if image.ndim == 2:
        overlay = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    else:
        overlay = image.copy()
    _draw_roi_marker(overlay, roi_region)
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
    roi_region = _roi_region(rgb, config)
    candidate_region = roi_region & ~glare_mask
    mask, colonies = _select_threshold_result(gray, config, candidate_region)
    height, width = gray.shape
    if min(height, width) < 200:
        warnings.append(LOW_RESOLUTION_WARNING)
    if 0 < len(colonies) < 5:
        warnings.append(LOW_CANDIDATE_COUNT_WARNING)

    overlay = _make_overlay(rgb, colonies, glare_mask, roi_region)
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
