# Limitations

## Main-track rule (ICSE)

We count only main research-track papers. A paper counts as main track when its DBLP `crossref`, meaning the proceedings volume it belongs to, is exactly `conf/{venue}/{year}`. Satellite volumes have something after the year: `c` (companion), `w` (workshops), `seip`, `nier`, `seet`, or a workshop acronym like `ast` or `chase`. Those are excluded. The rule is `MAIN_TRACK_CROSSREF` in `src/shared/config.py`.

How well this works depends on how ICSE's proceedings were published each year:

| ICSE year | Main-track count | Notes |
|---|---|---|
| 2007–2009 | 89, 103, 70 | Separate companion volume, excluded |
| 2010 | 65 | Split into two volumes; only volume 1 (research track) is counted. Volume 2 (151 papers, mostly companion material) is excluded |
| **2011–2013** | **214, 239, 242** | **Every track in a single volume, so these years can't be separated by crossref and include short papers, industry, education and demo papers** |
| 2014 | 99 | Separate companion volume, excluded |
| 2015 | 86 | Split into two volumes; only volume 1 counted. Volume 2 (215 papers) excluded |
| 2016–2025 | 101, 68, 153, 109, 129, 138, 199, 211, 237, 245 | Companion and track volumes (`c`, `seip`, `nier`, `seet`, ...) separate and excluded |

**ICSE 2011–2013 are inflated.** Their counts are 2–3 times the research-track size of the years around them, because the extra tracks are mixed in. Any ICSE trend that includes these years compares a broader mix of papers there against research-track-only papers in other years. Treat them with caution, or leave them out of ICSE trend lines.

**Low counts in 2014, 2016 and 2017 are not a data problem.** Those are the actual research-track sizes. Earlier analyses read them as dips, but the higher numbers around them were the ones inflated by companion material.

The geo repo's published ICSE counts match ours for 2016–2025. For 2010 and 2015 they're higher, because it scraped both volumes.

## Name matching (DBLP ↔ OpenAlex)

Author names and order come from DBLP, and affiliations from OpenAlex, so each DBLP author is matched by name to an OpenAlex authorship. The rules are listed in the docstring of `names_match()` in `src/shared/name_match.py`.

**198 of the 15,018 authorships with an OpenAlex record (1.3%) still have no match.** They get no affiliations, so their region is `unknown`. Their gender is unaffected, because it comes from the DBLP name. Another 42 matched an OpenAlex authorship at a different position. All 240 are listed in `data/silver/position_mismatches.jsonl`.

Most remaining misses are spelling differences (`Matthias Galster` / `Matthias Galstery`, `Sonal Mahajan` / `Sonai Mahajan`) or a name part present on only one side (`Eiji Adachi Barbosa` / `Eiji Adachi`). Some names are written differently in OpenAlex: in Greek, Cyrillic or Japanese script (`Panos Louridas` / `Πάνος Λουρίδας`), with German transliteration (`Jörg Dörr` / `Joerg Doerr`), or wrapped in invisible formatting characters. A few authors aren't in OpenAlex's author list at all.

## Country coverage

54 of 3,828 papers (1.4%) have no author with a known country. The rate is highest in WICSA 2007, 2008 and 2011 (14 of 139 papers, 10%), so ICSA's regional shares before 2013 are less certain than later ones.

## OpenAlex revisions

OpenAlex re-matches raw affiliation strings to institutions over time. Our responses were fetched on 2 November 2026. Comparing with geo_data's earlier fetch, 54 ICSE 2022–2024 papers have different countries, and every one matches our raw OpenAlex responses exactly. So the differences come from OpenAlex, not from our pipeline. For example:

- "Northeastern University" used to be matched to Universidad del Noreste (Mexico), and is now Northeastern University (US)
- "Microsoft" used to be matched to Microsoft Research (UK), and is now Microsoft (US)

This is why our China/US crossover year at ICSE differs from geo_data's (see [RESULTS.md](RESULTS.md)). A fresh OpenAlex fetch can shift regional numbers again.
