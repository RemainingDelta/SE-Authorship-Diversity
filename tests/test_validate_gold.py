import pathlib

import pytest

from shared.validate_gold import (
    REFERENCES,
    compare,
    country_share,
    female_share,
    first_year_ahead,
    main,
    region_share,
    validate,
)

GOLD_DIR = pathlib.Path(__file__).parents[1] / "data" / "gold"


def gender_row(venue, year, female, male, unclassified=0, unknown=0):
    """A gender_yearly.json row with only the fields validate_gold reads."""
    return {
        "venue": venue,
        "year": year,
        "joint_wicsa_ecsa": False,
        "all_authors": {
            "counts": {
                "female-presenting": female,
                "male-presenting": male,
                "unclassified": unclassified,
                "unknown": unknown,
            }
        },
    }


def paper_row(venue, year, total, counts, joint=False):
    """A region_yearly.json / country_yearly.json row."""
    return {
        "venue": venue,
        "year": year,
        "joint_wicsa_ecsa": joint,
        "total_papers": total,
        "counts": counts,
    }


# ── compare ───────────────────────────────────────────────────────────────────


def test_compare_passes_value_inside_tolerance():
    assert compare(19.0, 18.1, tolerance=2.0) == "pass"


def test_compare_passes_value_exactly_at_tolerance():
    # 22.2 - 20.2 is 2.0000000000000018 in floating point.
    assert compare(20.2, 22.2, tolerance=2.0) == "pass"


def test_compare_flags_value_above_tolerance():
    assert compare(25.0, 22.2, tolerance=2.0) == "flag"


def test_compare_flags_value_below_tolerance():
    assert compare(15.0, 18.1, tolerance=2.0) == "flag"


def test_compare_zero_tolerance_needs_exact_match():
    assert compare(2022, 2022, tolerance=0) == "pass"
    assert compare(2023, 2022, tolerance=0) == "flag"


# ── female_share ──────────────────────────────────────────────────────────────


def test_female_share_pools_counts_across_years():
    rows = [
        gender_row("ICSE", 2008, 10, 90),
        gender_row("ICSE", 2009, 30, 70),
        gender_row("ICSE", 2010, 0, 300),
    ]
    # Pooled: 40 / 500 = 8.0. The mean of the yearly shares (10, 30, 0) would
    # be 13.3. The gender repo's published period shares are pooled.
    assert female_share(rows, [("ICSE", y) for y in (2008, 2009, 2010)]) == 8.0


def test_female_share_leaves_out_unclassified_and_unknown():
    rows = [gender_row("ICSE", 2008, 20, 80, unclassified=50, unknown=50)]
    assert female_share(rows, [("ICSE", 2008)]) == 20.0


def test_female_share_only_reads_requested_cells():
    rows = [gender_row("ICSE", 2008, 20, 80), gender_row("ECSA", 2008, 90, 10)]
    assert female_share(rows, [("ICSE", 2008)]) == 20.0


def test_missing_cell_raises():
    rows = [gender_row("ICSE", 2008, 20, 80)]
    with pytest.raises(ValueError, match="ICSE 2009"):
        female_share(rows, [("ICSE", 2008), ("ICSE", 2009)])


# ── region_share / country_share ──────────────────────────────────────────────


def test_region_share_divides_by_all_papers():
    rows = [
        paper_row("ICSA", 2011, 10, {"W. Europe": 6, "unknown": 2}),
        paper_row("ICSA", 2012, 30, {"W. Europe": 14, "unknown": 0}, joint=True),
    ]
    # (6 + 14) / (10 + 30); unknown papers stay in the denominator, as in geo_data.
    assert region_share(rows, [("ICSA", 2011), ("ICSA", 2012)], "W. Europe") == 50.0


def test_country_share_leaves_unknown_papers_out_of_denominator():
    rows = [paper_row("ICSE", 2022, 110, {"US": 40, "CN": 50, "unknown": 10})]
    # 40 / (110 - 10), as geo_data only counted papers with a country code.
    assert country_share(rows, [("ICSE", 2022)], "US") == 40.0


def test_country_share_absent_country_is_zero():
    rows = [paper_row("ICSE", 2010, 50, {"US": 40, "unknown": 0})]
    assert country_share(rows, [("ICSE", 2010)], "CN") == 0.0


# ── first_year_ahead ──────────────────────────────────────────────────────────


def test_first_year_ahead_finds_crossover():
    rows = [
        paper_row("ICSE", 2020, 100, {"US": 50, "CN": 40}),
        paper_row("ICSE", 2021, 100, {"US": 45, "CN": 45}),
        paper_row("ICSE", 2022, 100, {"US": 40, "CN": 50}),
        paper_row("ECSA", 2019, 100, {"US": 1, "CN": 9}),
    ]
    assert first_year_ahead(rows, "ICSE", "CN", "US") == 2022


def test_first_year_ahead_none_when_never_ahead():
    rows = [paper_row("ICSE", 2020, 100, {"US": 50, "CN": 40})]
    assert first_year_ahead(rows, "ICSE", "CN", "US") is None


# ── full gold output ──────────────────────────────────────────────────────────


def test_every_reference_runs_on_committed_gold():
    results = validate(GOLD_DIR, tolerance=2.0)
    assert len(results) == len(REFERENCES)
    for result in results:
        assert isinstance(result["actual"], (int, float))
        assert result["status"] in ("pass", "flag")


def test_main_prints_table_and_summary(capsys):
    main([str(GOLD_DIR)])
    out = capsys.readouterr().out
    for ref in REFERENCES:
        assert ref.label in out
    assert "passed" in out and "flagged" in out
