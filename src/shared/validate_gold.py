"""Compare gold numbers with the results both original repos published.

Each reference value is recomputed from our gold files in the same unit and
with the same denominator its repo used, and flagged when it differs by more
than the tolerance (in percentage points).

A flag is not automatically a bug. The new pipeline counts main-track papers
only and each author's first affiliation only, and OpenAlex and DBLP revise
their data, so some differences are expected. Explain each flag in the PR or
open it as a Bug.

    PYTHONPATH=src python -m shared.validate_gold [gold_dir] [--tolerance 2.0]
"""

import argparse
import json
import pathlib
from collections.abc import Callable
from dataclasses import dataclass

from geo.gold import COUNTRY_FILENAME, REGION_FILENAME
from shared.config import UNKNOWN_REGION

ROOT = pathlib.Path(__file__).parents[2]
GOLD_DIR = ROOT / "data" / "gold"
GENDER_FILENAME = "gender_yearly.json"

# Percentage points. ICSA 2022-2024 has 51 papers, so one paper moves a
# regional share by about 2 points.
DEFAULT_TOLERANCE = 2.0
DECIMALS = 1  # both repos published one decimal place

GENDER_SOURCE = "gender docs/RESULTS.md"
GEO_SOURCE = "geo results.md"
# results.md gives no US or China percentages, only raw counts, so these were
# computed from geo_data's data/clean/icse_with_regions.json with its own
# method (calculate_proportions_by_country in more_proportions.py).
GEO_DATA_SOURCE = "geo data/clean"


def _years(venue, first, last):
    """(venue, year) cells for an inclusive year range."""
    return [(venue, year) for year in range(first, last + 1)]


# geo_data's ICSA series used ECSA for 2010 (no WICSA that year) and the joint
# WICSA/ECSA volume for 2012. The same mix is rebuilt here only so the
# comparison is like for like; the new project never counts ECSA as ICSA.
GEO_ICSA_2010_2012 = [("ECSA", 2010), ("ICSA", 2011), ("ICSA", 2012)]


def compare(actual, expected, tolerance) -> str:
    """'pass' when actual is within tolerance of expected, else 'flag'."""
    # The epsilon keeps float noise (22.2 - 20.2 = 2.0000000000000018) from
    # flagging a difference exactly at the tolerance.
    return "pass" if abs(actual - expected) <= tolerance + 1e-9 else "flag"


def _select(rows, cells):
    """Gold rows for the given (venue, year) cells. Every cell must exist."""
    wanted = set(cells)
    selected = [r for r in rows if (r["venue"], r["year"]) in wanted]
    missing = wanted - {(r["venue"], r["year"]) for r in selected}
    if missing:
        names = ", ".join(f"{venue} {year}" for venue, year in sorted(missing))
        raise ValueError(f"No gold rows for {names}")
    return selected


def _pct(part, whole):
    return round(part / whole * 100, DECIMALS)


def female_share(rows, cells):
    """Female-presenting % of classified author slots, pooled over the cells.

    Pooled (summed counts), not a mean of yearly percentages, because that is
    how the gender repo's period figures were computed. Unclassified and
    unknown names stay out of the denominator, as in gender.gold.
    """
    female = male = 0
    for row in _select(rows, cells):
        counts = row["all_authors"]["counts"]
        female += counts["female-presenting"]
        male += counts["male-presenting"]
    return _pct(female, female + male)


def region_share(rows, cells, region):
    """% of papers with at least one author in the region, out of all papers.

    This is geo_data's regional method: papers whose region is unknown stay in
    the denominator.
    """
    selected = _select(rows, cells)
    papers = sum(r["counts"][region] for r in selected)
    return _pct(papers, sum(r["total_papers"] for r in selected))


def country_share(rows, cells, code):
    """% of papers with at least one author in the country.

    geo_data's country tables only counted papers that had a country code, so
    papers whose country is unknown are left out of the denominator.
    """
    selected = _select(rows, cells)
    known = sum(r["total_papers"] - r["counts"][UNKNOWN_REGION] for r in selected)
    return _pct(sum(r["counts"].get(code, 0) for r in selected), known)


def first_year_ahead(rows, venue, code, other):
    """First year `code` is on more of the venue's papers than `other`, or None."""
    by_year = {}
    for row in rows:
        if row["venue"] == venue:
            ahead, behind = by_year.get(row["year"], (0, 0))
            by_year[row["year"]] = (
                ahead + row["counts"].get(code, 0),
                behind + row["counts"].get(other, 0),
            )
    return next((y for y in sorted(by_year) if by_year[y][0] > by_year[y][1]), None)


@dataclass(frozen=True)
class Reference:
    label: str
    source: str
    expected: float
    actual: Callable[[dict], float | None]  # gold tables by name -> our value
    tolerance: float | None = None  # None: use the run's tolerance


def _female(venue, first, last):
    return lambda gold: female_share(gold["gender"], _years(venue, first, last))


def _region(cells, region):
    return lambda gold: region_share(gold["region"], cells, region)


def _country(cells, code):
    return lambda gold: country_share(gold["country"], cells, code)


ICSE_2010_2012 = _years("ICSE", 2010, 2012)
ICSE_2022_2024 = _years("ICSE", 2022, 2024)
ICSA_2022_2024 = _years("ICSA", 2022, 2024)

REFERENCES = [
    # Gender repo: female-presenting share of classified author slots.
    Reference(
        "ICSE female %, 2008-2013", GENDER_SOURCE, 18.1, _female("ICSE", 2008, 2013)
    ),
    Reference(
        "ICSE female %, 2019-2023", GENDER_SOURCE, 22.2, _female("ICSE", 2019, 2023)
    ),
    Reference(
        "ECSA female %, 2019-2023", GENDER_SOURCE, 24.8, _female("ECSA", 2019, 2023)
    ),
    # Geo repo: % of papers with an author in the region.
    Reference(
        "ICSA W. Europe % of papers, 2010-2012",
        GEO_SOURCE,
        65.2,
        _region(GEO_ICSA_2010_2012, "W. Europe"),
    ),
    Reference(
        "ICSA W. Europe % of papers, 2022-2024",
        GEO_SOURCE,
        68.6,
        _region(ICSA_2022_2024, "W. Europe"),
    ),
    Reference(
        "ICSA Asia-Pacific % of papers, 2010-2012",
        GEO_SOURCE,
        10.3,
        _region(GEO_ICSA_2010_2012, "Asia-Pacific"),
    ),
    Reference(
        "ICSA Asia-Pacific % of papers, 2022-2024",
        GEO_SOURCE,
        21.6,
        _region(ICSA_2022_2024, "Asia-Pacific"),
    ),
    Reference(
        "ICSE W. Europe % of papers, 2010-2012",
        GEO_SOURCE,
        40.2,
        _region(ICSE_2010_2012, "W. Europe"),
    ),
    Reference(
        "ICSE W. Europe % of papers, 2022-2024",
        GEO_SOURCE,
        24.1,
        _region(ICSE_2022_2024, "W. Europe"),
    ),
    Reference(
        "ICSE Asia-Pacific % of papers, 2010-2012",
        GEO_SOURCE,
        16.0,
        _region(ICSE_2010_2012, "Asia-Pacific"),
    ),
    Reference(
        "ICSE Asia-Pacific % of papers, 2022-2024",
        GEO_SOURCE,
        55.3,
        _region(ICSE_2022_2024, "Asia-Pacific"),
    ),
    # Geo repo: % of papers (with a known country) with an author in the country.
    Reference(
        "ICSE US % of papers, 2010-2012",
        GEO_DATA_SOURCE,
        44.5,
        _country(ICSE_2010_2012, "US"),
    ),
    Reference(
        "ICSE US % of papers, 2022-2024",
        GEO_DATA_SOURCE,
        38.1,
        _country(ICSE_2022_2024, "US"),
    ),
    Reference(
        "ICSE China % of papers, 2010-2012",
        GEO_DATA_SOURCE,
        5.5,
        _country(ICSE_2010_2012, "CN"),
    ),
    Reference(
        "ICSE China % of papers, 2022-2024",
        GEO_DATA_SOURCE,
        44.9,
        _country(ICSE_2022_2024, "CN"),
    ),
    # results.md: "The US led every single year from 2010-2021. China overtook
    # the US in 2022." geo_data's own papers-per-country counts agree.
    Reference(
        "ICSE first year China on more papers than US",
        GEO_SOURCE,
        2022,
        lambda gold: first_year_ahead(gold["country"], "ICSE", "CN", "US"),
        tolerance=0,
    ),
]


def load_gold(gold_dir=GOLD_DIR):
    gold_dir = pathlib.Path(gold_dir)
    files = {
        "gender": GENDER_FILENAME,
        "region": REGION_FILENAME,
        "country": COUNTRY_FILENAME,
    }
    return {
        name: json.loads((gold_dir / filename).read_text(encoding="utf-8"))
        for name, filename in files.items()
    }


def validate(gold_dir=GOLD_DIR, tolerance=DEFAULT_TOLERANCE):
    """Check every reference against the gold files; one result dict each."""
    gold = load_gold(gold_dir)
    results = []
    for ref in REFERENCES:
        actual = ref.actual(gold)
        tol = tolerance if ref.tolerance is None else ref.tolerance
        if actual is None:
            status, diff = "flag", None
        else:
            status = compare(actual, ref.expected, tol)
            diff = round(actual - ref.expected, DECIMALS)
        results.append(
            {
                "label": ref.label,
                "source": ref.source,
                "expected": ref.expected,
                "actual": actual,
                "diff": diff,
                "tolerance": tol,
                "status": status,
            }
        )
    return results


def _fmt(value, sign=False):
    if value is None:
        return "-"
    if isinstance(value, int):
        return f"{value:+d}" if sign else str(value)
    return f"{value:+.1f}" if sign else f"{value:.1f}"


def print_table(results):
    width = max(len(r["label"]) for r in results)
    header = f"{'Check':<{width}}  {'Published':>9}  {'Gold':>6}  {'Diff':>5}"
    print(f"{header}  {'Tol':>3}  Status  Source")
    for r in results:
        print(
            f"{r['label']:<{width}}  {_fmt(r['expected']):>9}  "
            f"{_fmt(r['actual']):>6}  {_fmt(r['diff'], sign=True):>5}  "
            f"{r['tolerance']:>3g}  {r['status'].upper():<6}  {r['source']}"
        )
    flagged = sum(r["status"] == "flag" for r in results)
    print(f"\n{len(results) - flagged} passed, {flagged} flagged")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("gold_dir", nargs="?", default=GOLD_DIR)
    parser.add_argument(
        "--tolerance",
        type=float,
        default=DEFAULT_TOLERANCE,
        help=f"allowed difference in percentage points (default {DEFAULT_TOLERANCE})",
    )
    args = parser.parse_args(argv)
    print_table(validate(args.gold_dir, args.tolerance))


if __name__ == "__main__":
    main()
