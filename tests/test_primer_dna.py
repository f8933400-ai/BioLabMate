import pytest

from src.calculations.primer_dna import (
    PrimerDNAError,
    WARNING_CONTAINS_N,
    WARNING_TM_DIFFERENCE_HIGH,
    analyze_primer,
    analyze_primer_pair,
    at_percent,
    calculate_primer_dilution,
    gc_percent,
    reverse_complement,
    simple_tm,
)


def test_gc_and_at_percent_use_total_sequence_length():
    sequence = "ATGCN"

    assert gc_percent(sequence) == 40.0
    assert at_percent(sequence) == 40.0


def test_reverse_complement_preserves_n():
    assert reverse_complement("ATGCN") == "NGCAT"


def test_tm_short_sequence_uses_wallace_rule():
    assert simple_tm("ATGC") == 12


def test_tm_long_sequence_uses_simplified_formula():
    sequence = "ATGCGTACGTAGCTAGCTAG"
    expected = 64.9 + 41 * ((sequence.count("G") + sequence.count("C")) - 16.4) / len(sequence)

    assert simple_tm(sequence) == pytest.approx(expected)


def test_invalid_primer_characters_are_rejected():
    with pytest.raises(PrimerDNAError, match="A/T/G/C/N"):
        analyze_primer("ATGXB")


def test_primer_with_n_gets_warning():
    analysis = analyze_primer("ATGCNNNNATGCNNNNAT")

    assert WARNING_CONTAINS_N in analysis.warnings


def test_primer_pair_tm_difference_warning():
    pair = analyze_primer_pair("AAAAAAAAAAAAAAAAAAAA", "GCGCGCGCGCGCGCGCGCGC")

    assert WARNING_TM_DIFFERENCE_HIGH in pair.pair_warnings


def test_primer_dilution_calculation():
    result = calculate_primer_dilution(stock_concentration=100, target_concentration=10, final_volume=50)

    assert result.stock_volume == 5
    assert result.diluent_volume == 45


def test_primer_dilution_rejects_target_above_stock():
    with pytest.raises(PrimerDNAError, match="cannot exceed stock"):
        calculate_primer_dilution(stock_concentration=10, target_concentration=20, final_volume=50)
