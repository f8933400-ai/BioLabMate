import pytest

from src.calculations.pcr import PCRCalculationError, calculate_pcr_master_mix, pcr_result_rows


def test_pcr_master_mix_calculates_per_reaction_and_total_volumes():
    result = calculate_pcr_master_mix(
        sample_count=4,
        replicates=2,
        reaction_volume_ul=25,
        overage_percent=0,
        component_volumes_ul={
            "buffer": 5,
            "dntp": 0.5,
            "forward_primer": 0.5,
            "reverse_primer": 0.5,
            "polymerase": 0.25,
            "template": 1,
        },
    )

    assert result.reaction_count == 8
    assert result.effective_reaction_count == pytest.approx(8)
    assert result.per_reaction_volumes["water"] == pytest.approx(17.25)
    assert result.total_volumes["buffer"] == pytest.approx(40)
    assert result.total_volume_ul == pytest.approx(200)


def test_pcr_master_mix_applies_overage():
    result = calculate_pcr_master_mix(
        sample_count=4,
        replicates=2,
        reaction_volume_ul=25,
        overage_percent=10,
        component_volumes_ul={
            "buffer": 5,
            "dntp": 0.5,
            "forward_primer": 0.5,
            "reverse_primer": 0.5,
            "polymerase": 0.25,
            "template": 1,
        },
    )

    assert result.effective_reaction_count == pytest.approx(8.8)
    assert result.total_volumes["buffer"] == pytest.approx(44)
    assert result.total_volumes["water"] == pytest.approx(151.8)
    assert result.total_volume_ul == pytest.approx(220)


def test_pcr_master_mix_rejects_negative_water_volume():
    with pytest.raises(PCRCalculationError):
        calculate_pcr_master_mix(
            sample_count=1,
            replicates=1,
            reaction_volume_ul=10,
            overage_percent=0,
            component_volumes_ul={
                "buffer": 5,
                "dntp": 2,
                "forward_primer": 2,
                "reverse_primer": 2,
                "polymerase": 1,
                "template": 1,
            },
        )


@pytest.mark.parametrize(
    ("sample_count", "replicates"),
    [
        (0, 1),
        (1, 0),
        (-1, 1),
        (1, -1),
        (1.5, 1),
        (1, "2.5"),
    ],
)
def test_pcr_master_mix_rejects_invalid_sample_count_or_replicates(sample_count, replicates):
    with pytest.raises(PCRCalculationError):
        calculate_pcr_master_mix(
            sample_count=sample_count,
            replicates=replicates,
            reaction_volume_ul=25,
            overage_percent=0,
            component_volumes_ul={
                "buffer": 5,
                "dntp": 0.5,
                "forward_primer": 0.5,
                "reverse_primer": 0.5,
                "polymerase": 0.25,
                "template": 1,
            },
        )


def test_pcr_result_rows_include_total_row():
    result = calculate_pcr_master_mix(
        sample_count=1,
        replicates=1,
        reaction_volume_ul=20,
        overage_percent=0,
        component_volumes_ul={
            "buffer": 4,
            "dntp": 0.4,
            "forward_primer": 0.4,
            "reverse_primer": 0.4,
            "polymerase": 0.2,
            "template": 1,
        },
    )

    rows = pcr_result_rows(result)

    assert rows[-1]["component"] == "total"
    assert rows[-1]["per_reaction_ul"] == pytest.approx(20)
