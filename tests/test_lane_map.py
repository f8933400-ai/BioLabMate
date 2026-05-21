import pytest

from src.calculations.lane_map import LaneMapError, create_lane_map


def test_lane_map_assigns_samples_after_controls():
    rows = create_lane_map(
        lane_count=8,
        sample_prefix="S",
        sample_count=3,
        marker_lane_count=1,
        positive_control_count=1,
        negative_control_count=1,
        expected_size_bp=500,
        notes="Expected PCR product",
    )

    assert [row["lane"] for row in rows] == [1, 2, 3, 4, 5, 6]
    assert [row["role"] for row in rows] == [
        "Marker / Ladder",
        "Positive Control",
        "Negative Control",
        "Sample",
        "Sample",
        "Sample",
    ]
    assert rows[3]["sample_id"] == "S1"
    assert rows[3]["expected_size_bp"] == 500
    assert rows[3]["notes"] == "Expected PCR product"


def test_lane_map_adds_marker_lane():
    rows = create_lane_map(
        lane_count=8,
        sample_prefix="DNA",
        sample_count=2,
        marker_lane_count=1,
        positive_control_count=0,
        negative_control_count=0,
        expected_size_bp=750,
    )

    assert rows[0] == {
        "lane": 1,
        "sample_id": "Marker / Ladder 1",
        "role": "Marker / Ladder",
        "expected_size_bp": "",
        "notes": "Marker / Ladder",
    }
    assert rows[1]["sample_id"] == "DNA1"


def test_lane_map_adds_positive_and_negative_controls():
    rows = create_lane_map(
        lane_count=8,
        sample_prefix="S",
        sample_count=1,
        marker_lane_count=0,
        positive_control_count=1,
        negative_control_count=1,
        expected_size_bp="1000",
    )

    assert [(row["lane"], row["role"], row["sample_id"], row["expected_size_bp"]) for row in rows] == [
        (1, "Positive Control", "Positive Control 1", 1000),
        (2, "Negative Control", "Negative Control 1", ""),
        (3, "Sample", "S1", 1000),
    ]


def test_lane_map_rejects_capacity_overflow():
    with pytest.raises(LaneMapError):
        create_lane_map(
            lane_count=4,
            sample_prefix="S",
            sample_count=3,
            marker_lane_count=1,
            positive_control_count=1,
            negative_control_count=1,
            expected_size_bp=500,
        )


def test_lane_map_rejects_invalid_lane_count():
    with pytest.raises(LaneMapError):
        create_lane_map(
            lane_count=0,
            sample_prefix="S",
            sample_count=1,
            marker_lane_count=1,
            positive_control_count=0,
            negative_control_count=0,
            expected_size_bp=500,
        )
