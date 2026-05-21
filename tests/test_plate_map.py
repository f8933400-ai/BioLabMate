import pytest

from src.calculations.plate_map import PlateMapError, create_plate_map


def test_plate_map_assigns_samples_row_major():
    rows = create_plate_map(
        sample_prefix="S",
        sample_count=3,
        replicates=1,
        blank_count=0,
        positive_control_count=0,
        negative_control_count=0,
    )

    assert [row["well"] for row in rows] == ["A1", "A2", "A3"]
    assert [row["sample_id"] for row in rows] == ["S1", "S2", "S3"]
    assert all(row["role"] == "Sample" for row in rows)


def test_plate_map_assigns_replicates():
    rows = create_plate_map(
        sample_prefix="S",
        sample_count=2,
        replicates=3,
        blank_count=0,
        positive_control_count=0,
        negative_control_count=0,
    )

    assert [(row["sample_id"], row["replicate"]) for row in rows] == [
        ("S1", 1),
        ("S1", 2),
        ("S1", 3),
        ("S2", 1),
        ("S2", 2),
        ("S2", 3),
    ]


def test_plate_map_adds_controls_before_samples():
    rows = create_plate_map(
        sample_prefix="S",
        sample_count=1,
        replicates=1,
        blank_count=1,
        positive_control_count=1,
        negative_control_count=1,
    )

    assert [(row["well"], row["role"], row["sample_id"]) for row in rows] == [
        ("A1", "Blank", "Blank 1"),
        ("A2", "Positive Control", "Positive Control 1"),
        ("A3", "Negative Control", "Negative Control 1"),
        ("A4", "Sample", "S1"),
    ]


def test_plate_map_rejects_capacity_overflow():
    with pytest.raises(PlateMapError):
        create_plate_map(
            sample_prefix="S",
            sample_count=49,
            replicates=2,
            blank_count=0,
            positive_control_count=0,
            negative_control_count=0,
        )


def test_plate_map_accepts_exact_capacity():
    rows = create_plate_map(
        sample_prefix="S",
        sample_count=48,
        replicates=2,
        blank_count=0,
        positive_control_count=0,
        negative_control_count=0,
    )

    assert len(rows) == 96
    assert rows[-1]["well"] == "H12"


def test_plate_map_rejects_empty_sample_prefix():
    with pytest.raises(PlateMapError):
        create_plate_map(
            sample_prefix=" ",
            sample_count=1,
            replicates=1,
            blank_count=0,
            positive_control_count=0,
            negative_control_count=0,
        )
