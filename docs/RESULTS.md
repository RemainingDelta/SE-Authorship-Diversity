# Results

Findings from the gold files in `data/gold/` as of this commit. They cover the **main research track** of ICSE, ECSA and ICSA (WICSA before 2017), 2007–2025: 3,828 papers and 15,026 author slots. MSR isn't included yet (#18). Update this page whenever gold is rebuilt.

## How to read the numbers

- **Gender figures count author slots:** one per author per paper, so someone with three papers counts three times. A share is female-presenting authors as a % of authors whose gender could be classified (Genderize probability ≥ 0.70). 12.3% of author slots are `unclassified` and 0.9% are `unknown`; both are left out of the denominator.
- **Regional figures count papers.** A paper counts once in every region its authors come from (each author's primary affiliation), so a column can add up to more than 100%. Papers with no author of known country get their own row (coverage is in [LIMITATIONS.md](LIMITATIONS.md)).
- **Gender × region** counts author slots by the region of each author's own primary affiliation.
- **Periods** pool the counts of all their years: 2007–2012, 2013–2018, 2019–2025.
- **Per-venue figures leave out the joint WICSA/ECSA years** (2009 and 2012, 101 papers). Combined figures count them once.

## Key findings

1. **Female-presenting authorship has risen slowly.** Across all three venues it went from 17.4% (2007–2012) to 18.3% (2013–2018) to 21.6% (2019–2025), and is 19.6% overall.
2. **First authors rose faster:** 17.5% → 19.8% → 23.7% across all venues, and 16.5% → 24.1% at ICSE.
3. **ICSA has the lowest share** (16.2% over all years) but reached 20.6% in 2019–2025. ECSA has the highest (21.4%).
4. **ICSE has shifted toward Asia-Pacific.** Papers with an Asia-Pacific author went from 14.4% (2007–2012) to 50.1% (2019–2025), while W. Europe fell from 37.8% to 24.8%. North America peaked at 60.1% in 2013–2018 and is 48.8% in 2019–2025.
5. **China has been on more ICSE papers than the US since 2023** (89 vs 78), after a near tie in 2022 (US 90, China 87). geo_data reported 2022. The difference comes from OpenAlex revising its affiliation data (see `docs/LIMITATIONS.md`).
6. **ECSA and ICSA remain W. European conferences:** 84.6% of ECSA papers and 70.6% of ICSA papers in 2019–2025 had a W. European author.
7. **E. Europe, Latin America, the Middle East and Africa stay small.** At ICSE, none of them is on more than 6% of papers in any period. Latin America does better at ECSA (8.6–10.9%).
8. **The female share differs by region.** It's lowest among W. European authors (16.2%), and higher among North American (21.0%) and Asia-Pacific (22.7%) authors. The other regions have too few classified authors to compare reliably (38 to 418).

## Gender by venue

Female-presenting % of classified author slots.

**All authors**

| Venue | 2007–2012 | 2013–2018 | 2019–2025 | All years | Classified slots |
|---|---|---|---|---|---|
| ICSE | 17.1 | 18.9 | 21.5 | 19.8 | 9,854 |
| ECSA | 20.9 | 19.7 | 23.4 | 21.4 | 1,522 |
| ICSA | 13.3 | 14.2 | 20.6 | 16.2 | 1,354 |
| **All venues** | 17.4 | 18.3 | 21.6 | 19.6 | 13,042 |

**First authors**

| Venue | 2007–2012 | 2013–2018 | 2019–2025 | All years | Classified slots |
|---|---|---|---|---|---|
| ICSE | 16.5 | 21.3 | 24.1 | 21.1 | 2,429 |
| ECSA | 20.5 | 19.5 | 22.7 | 20.8 | 475 |
| ICSA | 15.7 | 13.1 | 21.3 | 16.5 | 406 |
| **All venues** | 17.5 | 19.8 | 23.7 | 20.6 | 3,406 |

ICSE 2011–2013 include every track, not just research papers. Leaving them out changes ICSE's all-author share by at most 0.4 points (17.1 → 17.0 and 18.9 → 18.5).

## Regions by venue

% of papers with at least one author in the region. `Other` (a country missing from the region map) is 0 everywhere and left out.

**ICSE**

| Region | 2007–2012 | 2013–2018 | 2019–2025 |
|---|---|---|---|
| North America | 55.3 | 60.1 | 48.8 |
| W. Europe | 37.8 | 37.1 | 24.8 |
| E. Europe | 0.8 | 0.9 | 0.2 |
| Asia-Pacific | 14.4 | 22.4 | 50.1 |
| Latin America | 3.2 | 5.9 | 1.9 |
| Middle East | 1.9 | 1.7 | 1.0 |
| Africa | 0.4 | 0.5 | 0.1 |
| No known country | 2.4 | 0.8 | 0.4 |
| *Papers* | 780 | 749 | 1,268 |

Without ICSE 2011–2013, the first two periods are North America 56.9 / 59.2, W. Europe 34.3 / 35.7 and Asia-Pacific 11.9 / 25.4. The shift toward Asia-Pacific holds.

**ECSA**

| Region | 2007–2012 | 2013–2018 | 2019–2025 |
|---|---|---|---|
| North America | 9.8 | 7.9 | 9.0 |
| W. Europe | 78.7 | 81.1 | 84.6 |
| E. Europe | 3.4 | 3.7 | 1.3 |
| Asia-Pacific | 3.4 | 10.4 | 10.9 |
| Latin America | 8.6 | 9.8 | 10.9 |
| Middle East | 2.3 | 3.0 | 1.9 |
| Africa | 4.6 | 2.4 | 1.3 |
| No known country | 1.1 | 1.2 | 0.6 |
| *Papers* | 174 | 164 | 156 |

**ICSA**

| Region | 2007–2012 | 2013–2018 | 2019–2025 |
|---|---|---|---|
| North America | 27.3 | 21.1 | 14.0 |
| W. Europe | 51.8 | 73.3 | 70.6 |
| E. Europe | 1.4 | 5.0 | 2.2 |
| Asia-Pacific | 14.4 | 9.9 | 18.4 |
| Latin America | 2.2 | 3.7 | 7.4 |
| Middle East | 2.2 | 0.0 | 2.2 |
| Africa | 0.0 | 0.6 | 0.0 |
| No known country | 10.1 | 3.1 | 0.0 |
| *Papers* | 139 | 161 | 136 |

ICSA's 2007–2012 column is WICSA 2007, 2008 and 2011 only: WICSA wasn't held in 2010, and 2009 and 2012 were joint with ECSA. 10% of those papers have no known country, so treat that column with care.

## ICSE: US and China

Papers with at least one author in each country.

| Year | US | China | Papers |
|---|---|---|---|
| 2019 | 57 | 28 | 109 |
| 2020 | 61 | 40 | 129 |
| 2021 | 65 | 39 | 138 |
| 2022 | 90 | 87 | 199 |
| 2023 | 78 | 89 | 211 |
| 2024 | 82 | 111 | 237 |
| 2025 | 88 | 106 | 245 |

## Gender by author region

Female-presenting % of classified author slots, all venues (joint years counted once).

| Author region | All years | Classified slots | 2019–2025 | Classified slots |
|---|---|---|---|---|
| North America | 21.0 | 4,384 | 24.3 | 1,868 |
| W. Europe | 16.2 | 4,351 | 17.7 | 1,520 |
| Asia-Pacific | 22.7 | 3,029 | 22.4 | 2,271 |
| Latin America | 23.2 | 418 | 18.1 | 116 |
| Middle East | 34.3 | 102 | 31.8 | 22 |
| E. Europe | 16.8 | 101 | 44.4 | 18 |
| Africa | 28.9 | 38 | 25.0 | 4 |
| No known country | 13.1 | 619 | 15.5 | 193 |

Rows with only a few hundred classified slots or fewer swing widely between periods, so don't read trends into them.

## Validation

`PYTHONPATH=src python -m shared.validate_gold` recomputes 16 numbers published by the two source repos, in the same unit each one used. 14 reproduce within 2 percentage points. Both flags come from OpenAlex revising its affiliation data (#16):

- ICSE papers with a W. European author, 2022–2024: 21.9% here vs 24.1% published
- First year China is on more ICSE papers than the US: 2023 here vs 2022 published

## Caveats

- Gender is inferred from first names, not self-identified, hence "female-presenting" and "male-presenting".
- ICSE 2011–2013 include every track.
- ICSA's regional shares before 2013 are less certain.
- Some authorships couldn't be matched between DBLP and OpenAlex, so their region is unknown.

Details for each are in [LIMITATIONS.md](LIMITATIONS.md).
