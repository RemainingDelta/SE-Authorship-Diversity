# SE-Authorship-Diversity

A combined analysis of **gender and geographic diversity** in software engineering conference authorship. For each paper we look at who the authors are: inferred gender (from first names) and country/region (from institutional affiliation). We study how both have changed over time at ICSE, ECSA, and ICSA (WICSA before 2017), from 2007 to 2025. MSR is a stretch venue.

This repo merges two earlier projects into one shared pipeline:

- [se-author-gender-diversity](https://github.com/RemainingDelta/se-author-gender-diversity): gender of authors, using a bronze/silver/gold pipeline and a React dashboard
- [geo_data](https://github.com/amyhoyt625/geo_data): geography of authors, using DBLP scraping, OpenAlex affiliations, and analysis notebooks

> **Status:** the pipeline runs end to end for ICSE, ECSA and ICSA, 2007–2025 (main research track only), and its gold output has been checked against both source repos' published results. Findings are in [docs/RESULTS.md](docs/RESULTS.md). Still open: the dashboard and MSR. See [Open work](#open-work).

## Structure

```
SE-Authorship-Diversity/
├── src/
│   ├── ingest/        # Shared code that pulls data from DBLP and OpenAlex (used by both gender and geo)
│   ├── gender/        # Gender-only steps: cleaning names, Genderize lookups, classification
│   ├── geo/           # Geo-only steps: affiliation → country → region, regional statistics
│   ├── shared/
│   │   ├── config.py  # Single source of truth: venues, year range, region taxonomy
│   │   └── ...        # Silver builder, name matcher, gender × region gold, validation
│   └── run_pipeline.py  # Runs every stage in order, or one with --stage
├── data/
│   ├── bronze/        # Raw API responses, stored unchanged (DBLP, OpenAlex, Genderize)
│   ├── silver/        # Cleaned data joined into one row per author per paper
│   └── gold/          # Summary tables that the analysis and dashboard read
├── app/               # Dashboard (not built yet, #17)
├── tests/             # pytest suite; conftest.py puts src/ on sys.path
├── docs/              # Schema, limitations, results
└── .github/workflows/ # CI: ruff lint/format on src/, pytest on tests/
```

**Rule:** do not hard-code venues, years, or region labels inside a module. Import them from `shared.config`. Both source repos defined these separately in each script, and that's how they ended up disagreeing.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
make install
cp .env.example .env   # add GENDERIZE_API_KEY and OPENALEX_MAILTO
make ci                # ruff lint + format check + pytest (same as GitHub Actions)
```

Other targets: `make lint`, `make fix` (auto-format), `make test`, `make clean`, `make help`.

## Running the pipeline

```
dblp → main-track → openalex → genderize → silver → gold
```

```bash
make pipeline                    # every stage except dblp (the filtered DBLP file is committed)
make pipeline STAGE=gold         # one stage
PYTHONPATH=src python -m shared.validate_gold   # compare gold with the source repos' published numbers
```

**What's committed and what isn't:**

| Data | Committed? | Notes |
|---|---|---|
| `data/bronze/dblp/` | yes | Filtered DBLP records. Regenerate only from a new dump (below) |
| `data/bronze/openalex/` | **no** | ~3,800 raw responses, free to re-fetch. On a fresh clone, run `make pipeline STAGE=openalex` **before** `STAGE=silver`. Without them, silver is built with no affiliations and every region becomes `unknown` |
| `data/bronze/genderize/` | yes | Paid lookups. Never regenerate it (see below) |
| `data/silver/`, `data/gold/` | yes | Rebuild with `STAGE=silver` then `STAGE=gold` |

A fresh OpenAlex fetch gets OpenAlex's current data, which it revises over time, so regional numbers can shift slightly from the committed gold.

**Genderize is paid.** The cache holds every name already paid for, starting with the gender repo's 10,822. Only names missing from it are sent, after a yes/no prompt, and the cache is saved after every batch. Check the cost first with `PYTHONPATH=src python -m gender.genderize --dry-run`. The cache is keyed on DBLP names after `clean_name()`, so changing `clean_name()` would re-buy names already paid for.

### DBLP data (one-time, only needed to re-run ingestion)

The filtered DBLP records are committed at `data/bronze/dblp/icse_ecsa_icsa_filtered.json`, so most work doesn't need this. To regenerate them, download DBLP's bulk dump into the repo root (both files are gitignored). Don't use `curl -i`, because it writes HTTP headers into the file and corrupts it.

```bash
curl -L -o dblp.xml.gz https://dblp.org/xml/dblp.xml.gz   # ~1.1 GB
curl -L -o dblp.dtd https://dblp.org/xml/dblp.dtd
PYTHONPATH=src python -m ingest.dblp_dump                # writes data/bronze/dblp/icse_ecsa_icsa_filtered.json
```

DBLP's search API and HTML pages are behind an anti-bot check that blocks plain HTTP clients, but the bulk dump downloads fine with `curl`. DBLP rebuilds the dump regularly, so record counts can drift slightly between downloads.

## Shared config decisions

All of these live in `src/shared/config.py`, and the reasoning is written out in comments there.

- **Regions:** Middle East and Africa are kept as **separate** regions, giving seven regions plus `Other`. `geo_data` used three versions of this split. The data it actually produced, and its written methodology, both use separate regions. The merged label `Middle East & Africa` can be applied when making charts (`REGION_ROLLUPS`), but it should never be stored in silver/gold data.
- **ICSA lineage:** ICSA is WICSA before 2017 and ICSA from 2017 on. `geo_data` filled the years with no WICSA (2010, 2013) using ECSA. We don't do that here, because ECSA is now its own venue and those papers would be counted twice, so ICSA has no 2010 or 2013 data.
- **Joint WICSA/ECSA years (2009, 2012):** stored under ICSA with `joint_wicsa_ecsa: true`. They're left out of per-venue trends by default and counted once in combined totals.

## Docs

- [docs/SCHEMA.md](docs/SCHEMA.md): silver fields, allowed values, and the unit each gold file counts
- [docs/LIMITATIONS.md](docs/LIMITATIONS.md): what the data can't tell you (main-track rule, name matching, OpenAlex revisions)
- [docs/RESULTS.md](docs/RESULTS.md): findings from the current gold files

## Open work

Tracked as [GitHub issues](https://github.com/RemainingDelta/SE-Authorship-Diversity/issues). The main ones are the dashboard (#17) and MSR as a stretch venue (#18).

## Credits

This project builds on work by two teams:

- **Gender diversity**: [se-author-gender-diversity](https://github.com/RemainingDelta/se-author-gender-diversity). Contributors: Shiven Ajwaliya, Cheesepuff43, MaxoTaco, TimZeliff
- **Geographic diversity**: [geo_data](https://github.com/amyhoyt625/geo_data). Contributors: Amy Hoyt, Rona Liu-Zhong, Tina Jiang, mnz15
