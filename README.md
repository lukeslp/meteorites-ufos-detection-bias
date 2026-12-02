---
license: cc0-1.0
task_categories:
  - feature-extraction
language:
  - en
tags:
  - meteorites
  - ufo-sightings
  - detection-bias
  - astronomy
  - nuforc
  - nasa
  - geospatial
  - observation-bias
pretty_name: Meteorites vs UFOs - Detection Bias Study
size_categories:
  - 1K<n<10K
configs:
  - config_name: temporal_comparison
    data_files: meteorites_ufos_detection_bias.json
    field: temporal_comparison
    default: true
  - config_name: state_comparison
    data_files: meteorites_ufos_detection_bias.json
    field: state_comparison
  - config_name: meteorite_detail
    data_files: meteorites_ufos_detection_bias.json
    field: meteorite_detail
---

# Meteorites vs UFOs: Detection Bias Study

Both witnessed meteorite falls and UFO reports need someone looking at the sky at the right moment. I put the two side by side, by year and by US state, to see how differently they behave. Meteorite falls are physical events confirmed by a recovered rock. UFO reports are reports. The gap between the two series says more about who reports things, and where, than about the sky.

This is a small exploratory dataset, not a measurement of bias. Read the limitations before you use the state numbers.

## What's in the file

One JSON file, `meteorites_ufos_detection_bias.json`, holds a `metadata` block and three tables:

| Table | Rows | What it is |
|-------|------|------------|
| `temporal_comparison` | 124 | Witnessed meteorite falls (worldwide) and UFO reports per year, 1900 to 2023 |
| `state_comparison` | 58 | Falls and UFO reports per US state code, with a reports-per-fall ratio |
| `meteorite_detail` | 1,097 | Every witnessed fall in the source catalog, with a rough US state guess |

The "1,279 records" in the repository description is these three row counts added together. The tables have different columns, so treat them as three datasets.

![Two bar charts on a shared year axis: UFO reports per year climb after 1995 to a peak of 8,797 in 2014, while witnessed meteorite falls worldwide stay between about 3 and 10 a year and stop in 2013, where the catalog ends.](figures/reports_vs_falls_by_year.svg)

## Columns

`temporal_comparison`

| Column | Type | Meaning |
|--------|------|---------|
| `year` | int | Calendar year, 1900 to 2023 |
| `meteorite_falls` | int | Witnessed falls anywhere in the world with that year in the catalog. Always 0 after 2013, because the catalog snapshot ends there |
| `ufo_sightings` | int | NUFORC reports whose sighting date falls in that year, from any country |

`state_comparison`

| Column | Type | Meaning |
|--------|------|---------|
| `state` | string | Two-letter code as it appeared in the NUFORC location field. Includes DC, PR, GU, VI, UM, NB and the lowercase variants `Ca` and `Fl` |
| `meteorite_falls` | int | Falls of any year whose coordinates the merge script assigned to that state (the assigned falls run from 1807 to 2012) |
| `ufo_sightings` | int | NUFORC reports with that code, all years |
| `ufo_per_meteorite` | float or null | `ufo_sightings / meteorite_falls`, rounded to 0.1. Null when there are no falls |

`meteorite_detail`

| Column | Type | Meaning |
|--------|------|---------|
| `name` | string | Meteorite name in the Meteoritical Bulletin |
| `latitude`, `longitude` | float | Recorded find location in decimal degrees. Mason Gully has 0, 0, a placeholder |
| `date` | string or null | The fall year written as January 1 (`YYYY-01-01`). The source holds a year, not a day. 19 records have none |
| `year` | int or null | Same year as a number |
| `mass_g` | null | Empty in every record. The source file had no masses |
| `meteorite_class` | string | Classification, such as L6 or CM2 |
| `fall_type` | string | Always `Fell` |
| `us_state` | string or null | The merge script's state guess. See limitations |
| `is_us` | bool | True when `us_state` is set |

## Real records

```json
{"year": 2012, "meteorite_falls": 2, "ufo_sightings": 8212}
```

```json
{"state": "CA", "meteorite_falls": 3, "ufo_sightings": 16197, "ufo_per_meteorite": 5399.0}
```

```json
{"name": "Murchison", "latitude": -36.61667, "longitude": 145.2, "date": "1969-01-01", "year": 1969,
 "mass_g": null, "meteorite_class": "CM2", "fall_type": "Fell", "us_state": null, "is_us": false}
```

## How it was built

`create_merge.py` does all of it:

1. **Years.** It counts witnessed falls per year from the meteorite list and takes NUFORC report counts per year, keeps 1900 to 2025, and joins them on year. Years with no falls or no reports get 0.
2. **States.** For each fall inside a box around the contiguous United States (latitude 24 to 50, longitude -125 to -66) it picks the nearest of 48 state centers. It then joins those counts with NUFORC report counts per state code and divides.
3. **Detail.** It copies every fall and adds the state guess.

The NUFORC per-year and per-state counts were made upstream, in my data trove, from the `Occurred` and `Location` fields of the scrape described under Sources. The state code is the second-to-last part of the location when it contains "USA", otherwise the last part, kept if it is two characters long.

## What the numbers show

UFO reports per decade against witnessed falls per decade:

| Decade | Witnessed falls (world) | UFO reports |
|--------|------------------------:|------------:|
| 1900s | 55 | 4 |
| 1910s | 66 | 9 |
| 1920s | 69 | 8 |
| 1930s | 91 | 23 |
| 1940s | 58 | 153 |
| 1950s | 60 | 604 |
| 1960s | 59 | 1,770 |
| 1970s | 58 | 3,252 |
| 1980s | 56 | 2,802 |
| 1990s | 54 | 11,377 |
| 2000s | 59 | 43,599 |
| 2010s | 13 (catalog ends 2013) | 63,468 |
| 2020s (to 2023) | 0 (no catalog data) | 20,501 |

- Witnessed falls hold at roughly 55 to 70 a decade for a century (91 in the 1930s). That is the catalog's steady rate of recovered falls around the world.
- UFO reports grow about fifteenfold from the 1980s to the 2000s, and 93% of all reports with a year are from 1995 or later. The jump starts in a single year (553 reports in 1994, 1,527 in 1995). A step that sudden most likely reflects a change in how reports were collected, not in what was in the sky.
- By state, California (16,197), Florida (8,264), Washington (7,205), Texas (6,180) and New York (5,881) lead. Four of those are the four most populous states. Washington is not, and NUFORC is based there, which may help explain its place in the list.
- Across the 48 contiguous states, the rank correlation between UFO reports and assigned falls is weak (Spearman 0.24, using the state guesses as they are).

So does this show "detection bias"? Not as a measured effect. It shows that the two counts come from very different reporting systems. The ratio column ranks states mostly by how few falls they happen to have: Florida tops the list with 8,264 reports per fall because it has one fall.

## Limitations

- **The state guesses are often wrong.** Nearest-center matching inside a rectangle puts some Canadian and Mexican falls in US states and moves border falls into neighbors. An offline check against GeoNames places found 14 of the 159 falls marked `is_us` are in Canada or Mexico (Allende, a famous Mexican fall, is tagged TX), 34 are in a different state (Peekskill, New York, is tagged CT), and the 2 Hawaii falls are missed. Reassigning falls by that check changes the count for 29 states. The script never assigns Alaska or Hawaii.
- **Tiny denominators.** States have 0 to 14 assigned falls, so one fall more or less can halve or double a ratio. 17 rows have no ratio.
- **Different time windows.** State fall counts include every year in the catalog (47 of the 159 US-tagged falls are from before 1900). UFO counts are almost all from 1995 or later.
- **Different geography in the year table.** Falls are worldwide (about 84% of falls from 1900 on are outside the US). UFO reports are mostly from the US.
- **The meteorite series stops in 2013.** The zeros from 2014 to 2023 are missing data, not an absence of falls.
- **No normalization.** There is no population, land area, sky conditions, time of day or reporting effort in the data, so none of those can be tested here.
- **State codes are raw.** 374 reports sit under codes that are not one of the 50 states, including DC (152), PR (192) and the case variants `Ca` (1) and `Fl` (5).
- **Different totals.** The year table counts 147,570 reports. The state table counts 131,933, because reports outside the US or without a parseable two-letter code drop out.
- **Year-only dates.** Meteorite dates are years. 19 falls have no year, and 380 fall before 1900, so neither shows up in the year table.

## Usage

```python
import json

with open('meteorites_ufos_detection_bias.json') as f:
    data = json.load(f)

# Year-by-year comparison (the meteorite catalog ends in 2013)
for row in data['temporal_comparison']:
    if 2004 <= row['year'] <= 2013:
        print(f"{row['year']}: falls {row['meteorite_falls']}, UFO reports {row['ufo_sightings']:,}")

# Highest reports-per-fall ratios (read the limitations first)
ranked = sorted(
    [s for s in data['state_comparison'] if s['ufo_per_meteorite']],
    key=lambda x: x['ufo_per_meteorite'],
    reverse=True,
)
for s in ranked[:5]:
    print(f"{s['state']}: {s['ufo_per_meteorite']:,.0f} reports per fall (falls: {s['meteorite_falls']})")
```

The front matter at the top of this file declares each table as its own configuration for the Hugging Face `datasets` library:

```python
from datasets import load_dataset

states = load_dataset("lukeslp/meteorites-ufos-detection-bias", "state_comparison")
```

## Reproducing

The scripts use Python 3 and its standard library. Run the following from the repository root to prepare merge inputs offline from the published tables. This replays the merge; it does not independently rebuild the source data. I use the JSON snapshot present at repository revision `9eb3bd5`, with SHA-256 `41509e90b1f0e8b502357e67128a245a354b1242cdf383084953abd060e0b91a`.

```bash
python3 - <<'PY'
import hashlib
import json
from pathlib import Path

source = Path('meteorites_ufos_detection_bias.json').read_bytes()
expected = '41509e90b1f0e8b502357e67128a245a354b1242cdf383084953abd060e0b91a'
if hashlib.sha256(source).hexdigest() != expected:
    raise SystemExit('Dataset checksum differs from the documented snapshot')
data = json.loads(source)
fields = ('name', 'latitude', 'longitude', 'date',
          'mass_g', 'meteorite_class', 'fall_type')
inputs = {
    'witnessed_meteorite_falls.json': [
        {key: row[key] for key in fields}
        for row in data['meteorite_detail']
    ],
    'ufo_by_year.json': [
        {'year': row['year'], 'count': row['ufo_sightings']}
        for row in data['temporal_comparison']
    ],
    'ufo_by_state.json': [
        {'state': row['state'], 'count': row['ufo_sightings']}
        for row in data['state_comparison']
    ],
}
Path('inputs').mkdir(exist_ok=True)
for name, rows in inputs.items():
    Path('inputs', name).write_text(
        json.dumps(rows, indent=2, ensure_ascii=False), encoding='utf-8'
    )
PY
python3 create_merge.py \
  --meteorites inputs/witnessed_meteorite_falls.json \
  --ufo-by-year inputs/ufo_by_year.json \
  --ufo-by-state inputs/ufo_by_state.json \
  --out-dir replay
```

The output in `replay/meteorites_ufos_detection_bias.json` matches the committed JSON except for the `metadata.created` date. To check it:

```bash
python3 - <<'PY'
import json
from pathlib import Path

original = json.loads(Path('meteorites_ufos_detection_bias.json').read_text())
replayed = json.loads(Path('replay/meteorites_ufos_detection_bias.json').read_text())
for dataset in (original, replayed):
    dataset['metadata'].pop('created')
assert original == replayed
print('Replay matches, excluding metadata.created')
PY
```

The original meteorite input was `witnessed_meteorite_falls.json` from [data-poems/witnessed-meteorite-falls](https://github.com/data-poems/witnessed-meteorite-falls). The original UFO inputs were lists of `{"year": ..., "count": ...}` and `{"state": ..., "count": ...}`. Their source revision identifiers and checksums, and the procedure that extracted the aggregates from the raw scrape, are not recorded here. The replay above recovers only the fields and counts retained in this dataset. An independent source rebuild remains unavailable without those inputs and extraction details; the source-rights questions below also remain unresolved.

`python3 figures/make_chart.py` redraws the chart from the committed JSON.

## Sources and licensing

| Source | What I used | License status |
|--------|-------------|----------------|
| [Meteoritical Bulletin Database](https://www.lpi.usra.edu/meteor/), The Meteoritical Society, as republished in NASA's "Meteorite Landings" dataset on the NASA Open Data Portal | The 1,097 witnessed falls, by way of [data-poems/witnessed-meteorite-falls](https://github.com/data-poems/witnessed-meteorite-falls) (rows match one for one) | NASA's listing said "License not specified" and data.gov said no license information was provided. The catalog is compiled by The Meteoritical Society, so NASA's republication alone does not make it a US government work. The fields are facts: names, places, years and classes |
| [National UFO Reporting Center (NUFORC)](https://nuforc.org/) | Counts of reports per year and per state code, computed from Kyle McDonald's scrape published on Hugging Face as `kcimc/NUFORC` (147,890 reports, scraped January 16, 2024, file `nuforc_str.csv`). That dataset is no longer public on Hugging Face | Not public domain. NUFORC claims copyright on its pages, people who file reports keep ownership of them, and NUFORC's [terms of service](https://nuforc.org/terms/) forbid scraping or extracting material from the site without written consent. This file holds no individual reports, only counts per year and per state code |

I release my own work here (the merge script, the tables as compiled and this write-up) under [CC0 1.0](LICENSE). CC0 can only waive rights I hold. It does not cover NUFORC's reports or The Meteoritical Society's catalog, so please credit both when you use these numbers.

## Distribution

- **GitHub**: [lukeslp/meteorites-ufos-detection-bias](https://github.com/lukeslp/meteorites-ufos-detection-bias)
- **Hugging Face**: [lukeslp/meteorites-ufos-detection-bias](https://huggingface.co/datasets/lukeslp/meteorites-ufos-detection-bias)

## Structured Data (JSON-LD)

```json
{
  "@context": "https://schema.org",
  "@type": "Dataset",
  "name": "Meteorites vs UFOs: Detection Bias Study",
  "description": "Witnessed meteorite falls (Meteoritical Society catalog via NASA) beside counts of UFO reports (NUFORC), by year and by US state, with the limits of the comparison documented.",
  "url": "https://huggingface.co/datasets/lukeslp/meteorites-ufos-detection-bias",
  "license": "https://creativecommons.org/publicdomain/zero/1.0/",
  "creator": {
    "@type": "Person",
    "name": "Luke Steuber",
    "url": "https://lukesteuber.com"
  },
  "keywords": ["meteorites", "UFO sightings", "detection bias", "NUFORC", "NASA", "observation bias"],
  "temporalCoverage": "1900/2023",
  "spatialCoverage": {
    "@type": "Place",
    "name": "United States (state comparison), Global (meteorite detail and fall counts)"
  }
}
```
