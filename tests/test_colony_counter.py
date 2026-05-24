import cv2
import numpy as np
import pytest

from src.calculations.colony_counter import (
    ColonyCounterError,
    DetectionSettings,
    LOW_RESOLUTION_WARNING,
    apply_manual_correction,
    calculate_cfu_ml,
    detect_colonies,
    load_image,
)


def _light_plate(size: int = 160) -> np.ndarray:
    return np.full((size, size, 3), 220, dtype=np.uint8)


def _dark_photo_plate() -> np.ndarray:
    image = np.full((180, 320, 3), 28, dtype=np.uint8)
    cv2.circle(image, (150, 90), 78, (120, 120, 120), -1)
    cv2.circle(image, (150, 90), 82, (190, 190, 190), 3)
    for center in [
        (112, 54),
        (135, 52),
        (158, 56),
        (181, 61),
        (101, 82),
        (126, 82),
        (151, 84),
        (176, 86),
        (198, 88),
        (112, 113),
        (138, 116),
        (165, 119),
        (191, 121),
    ]:
        cv2.circle(image, center, 5, (232, 216, 130), -1)
    return image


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


def test_overlay_is_nonempty_for_detected_colonies():
    image = _light_plate()
    for center in [(40, 40), (90, 55), (70, 115)]:
        cv2.circle(image, center, 9, (45, 45, 45), -1)

    result = detect_colonies(image, DetectionSettings(min_area=80, max_area=500, min_circularity=0.55))

    assert result.auto_count == 3
    assert result.overlay.shape == image.shape
    assert np.any(result.overlay != image)


def test_auto_detection_counts_bright_colonies_on_dark_plate_photo():
    image = _dark_photo_plate()

    result = detect_colonies(image, DetectionSettings())

    assert result.auto_count >= 10
    assert result.mask.mean() > 1
    assert result.image_quality_flag == "Good"
    assert LOW_RESOLUTION_WARNING in result.warnings


def test_low_resolution_images_get_review_warning():
    image = _dark_photo_plate()

    result = detect_colonies(image, DetectionSettings())

    assert result.auto_count > 0
    assert LOW_RESOLUTION_WARNING in result.warnings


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


def test_full_image_roi_detects_demo_image():
    image = load_image("demo_data/colony_counter_demo.png")

    result = detect_colonies(image, DetectionSettings(roi_mode="full_image"))

    assert result.auto_count == 8
    assert result.settings.roi_mode == "full_image"


def test_auto_plate_mask_roi_detects_demo_image():
    image = load_image("demo_data/colony_counter_demo.png")

    result = detect_colonies(image, DetectionSettings(roi_mode="auto_plate_mask"))

    assert result.auto_count == 8
    assert result.settings.roi_mode == "auto_plate_mask"


def test_manual_rectangle_roi_limits_detection_area():
    image = _light_plate()
    for center in [(40, 40), (90, 55), (70, 115)]:
        cv2.circle(image, center, 9, (45, 45, 45), -1)

    result = detect_colonies(
        image,
        DetectionSettings(
            min_area=80,
            max_area=500,
            min_circularity=0.55,
            roi_mode="manual_rectangle",
            roi_x=0,
            roi_y=0,
            roi_width=70,
            roi_height=70,
        ),
    )

    assert result.auto_count == 1
    assert result.colonies[0]["centroid_x"] == 40.0
    assert result.settings.roi_mode == "manual_rectangle"
    assert result.mask[115, 70] == 0
    assert np.any(result.overlay != image)
    assert np.any(np.all(result.overlay == np.array([0, 180, 0], dtype=np.uint8), axis=-1))


def test_manual_rectangle_roi_rejects_out_of_bounds_and_too_small_area():
    image = _light_plate()

    with pytest.raises(ColonyCounterError, match="within the image bounds"):
        detect_colonies(
            image,
            DetectionSettings(roi_mode="manual_rectangle", roi_x=120, roi_y=120, roi_width=60, roi_height=60),
        )
    with pytest.raises(ColonyCounterError, match="too small"):
        detect_colonies(
            image,
            DetectionSettings(roi_mode="manual_rectangle", roi_x=10, roi_y=10, roi_width=5, roi_height=20),
        )


def test_demo_colony_image_default_auto_count_is_stable():
    image = load_image("demo_data/colony_counter_demo.png")

    result = detect_colonies(image, DetectionSettings())

    assert result.auto_count == 8
    assert result.mask.mean() > 1
