import cv2
import numpy as np
import pytest

from src.calculations.colony_counter import (
    ColonyCounterError,
    DetectionSettings,
    apply_manual_correction,
    calculate_cfu_ml,
    detect_colonies,
    load_image,
)


def _light_plate(size: int = 160) -> np.ndarray:
    return np.full((size, size, 3), 220, dtype=np.uint8)


def test_blank_image_returns_zero_colonies():
    image = np.full((120, 120, 3), 220, dtype=np.uint8)

    result = detect_colonies(image, DetectionSettings(min_area=20, max_area=500))

    assert result.auto_count == 0
    assert result.colonies == []


def test_simple_round_colonies_are_detected():
    image = _light_plate()
    for center in [(40, 40), (90, 55), (70, 115)]:
        cv2.circle(image, center, 9, (45, 45, 45), -1)

    result = detect_colonies(image, DetectionSettings(min_area=80, max_area=500, min_circularity=0.55))

    assert result.auto_count == 3
    assert [row["colony_id"] for row in result.colonies] == [1, 2, 3]


def test_area_and_circularity_filters_remove_artifacts():
    image = _light_plate()
    cv2.circle(image, (40, 40), 8, (45, 45, 45), -1)
    cv2.circle(image, (85, 40), 2, (45, 45, 45), -1)
    cv2.rectangle(image, (20, 100), (120, 106), (45, 45, 45), -1)

    result = detect_colonies(image, DetectionSettings(min_area=80, max_area=500, min_circularity=0.65))

    assert result.auto_count == 1
    assert result.colonies[0]["area"] >= 80


def test_manual_correction_adjusts_count():
    correction = apply_manual_correction(auto_count=5, removed_colony_ids="1, 4, 8", manual_added_count=2)

    assert correction["auto_count"] == 5
    assert correction["manual_removed_count"] == 2
    assert correction["manual_added_count"] == 2
    assert correction["corrected_count"] == 5
    assert correction["removed_colony_ids"] == [1, 4]


def test_cfu_ml_uses_selected_count_volume_and_dilution():
    result = calculate_cfu_ml(selected_count=50, dilution_factor=1000, plated_volume_ml=0.1)

    assert result["cfu_ml"] == 500_000
    assert result["warnings"] == []


def test_cfu_ml_warns_for_low_and_crowded_counts():
    low = calculate_cfu_ml(selected_count=12, dilution_factor=10, plated_volume_ml=0.1)
    crowded = calculate_cfu_ml(selected_count=350, dilution_factor=10, plated_volume_ml=0.1)

    assert "Low count" in low["warnings"][0]
    assert "TNTC" in crowded["warnings"][0]


def test_count_helpers_reject_fractional_counts():
    with pytest.raises(ColonyCounterError):
        apply_manual_correction(auto_count=5, removed_colony_ids="", manual_added_count="1.5")
    with pytest.raises(ColonyCounterError):
        calculate_cfu_ml(selected_count="12.5", dilution_factor=10, plated_volume_ml=0.1)


def test_detection_settings_reject_invalid_modes_and_ranges():
    image = _light_plate()

    with pytest.raises(ColonyCounterError):
        detect_colonies(image, DetectionSettings(threshold_method="magic"))
    with pytest.raises(ColonyCounterError):
        detect_colonies(image, DetectionSettings(min_area=100, max_area=20))
    with pytest.raises(ColonyCounterError):
        detect_colonies(image, DetectionSettings(manual_threshold=300))


def test_glare_area_sets_image_quality_warning():
    image = _light_plate()
    cv2.rectangle(image, (10, 10), (85, 85), (255, 255, 255), -1)

    result = detect_colonies(image, DetectionSettings(min_area=20, max_area=500))

    assert result.artifact_area_percent > 15
    assert result.image_quality_flag == "Poor"
    assert result.warnings


def test_demo_colony_image_is_detectable():
    image = load_image("demo_data/colony_counter_demo.png")

    result = detect_colonies(image, DetectionSettings(min_area=80, max_area=900, min_circularity=0.45))

    assert result.auto_count == 8
    assert result.image_quality_flag == "Good"
