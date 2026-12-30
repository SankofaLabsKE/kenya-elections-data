# Kenya Elections Data

An open, community-maintained collection of Kenya's election data, with the documentation and tools to analyse it.

## About

Kenya's election results are published by several bodies (IEBC, the Kenya Gazette, courts, parliament) in scattered formats, often as scanned PDFs, and boundaries have changed over time. This makes it hard for researchers, journalists, students and citizens to study electoral trends.

This project aims to:

- **Collect** results for every Kenyan general election, by-election and referendum, from multi-party elections in 1992 onwards (and earlier where records exist)
- **Standardise** the data into clean, well-documented, machine-readable formats
- **Document** where every number came from, so anything can be verified
- **Analyse** Kenya's electoral landscape using open, reproducible methods

## Project status

Early stage. We are building the reference data and collecting the first datasets. See the [roadmap](../../issues) and the coverage table below.

| Election | President | Governor | Senator | MP (National Assembly) | Woman Rep | MCA (Ward) | Status |
|----------|:---------:|:--------:|:-------:|:----------------------:|:---------:|:----------:|--------|
| 2022     | ✅ | ✅ | ✅ | ✅  | ✅ | ✅ | In progress |
| 2017 (incl. repeat presidential) | ⬜ | ✅ | ✅ | 🟨 | ✅ | ⬜ | Not In progress |
| 2013     | ⬜ | ✅ | ✅ | ⬜ | ✅ | ⬜ | In progress |
| 2007     | ⬜ | n/a | n/a | ⬜ | n/a | n/a | Not started |
| 2002     | ⬜ | n/a | n/a | ⬜ | n/a | n/a | Not started |
| 1997     | ⬜ | n/a | n/a | ⬜ | n/a | n/a | Not started |
| 1992     | ⬜ | n/a | n/a | ⬜ | n/a | n/a | Not started |
| Referendums (2005, 2010) | ⬜ | n/a | n/a | n/a | n/a | n/a | Not started |

⬜ not started  🟨 in progress  ✅ complete  n/a not applicable (position did not exist)

## Repository structure

```
data/
  raw/         Untouched source files, exactly as published. Never edited.
  processed/   Cleaned, standardised data, reproducible from raw/
  reference/   Counties, constituencies, wards, parties, boundary crosswalks
analysis/      Notebooks and scripts
scripts/       Cleaning and validation code
schemas/       Column definitions for each dataset type
docs/          Guides and methodology
```

## Principles

1. **Everything is sourced.** Every dataset names an original, verifiable source.
2. **Raw data is immutable.** Corrections happen in `processed/`, with documented changes.
3. **Everything is reproducible.** Processed data can be regenerated from raw data using scripts in this repo.
4. **Boundaries are handled explicitly.** Kenya's administrative units have changed (for example, 210 constituencies became 290, and provinces became 47 counties). We never silently match old and new units.
5. **Privacy is respected.** We publish aggregated results and publicly declared candidate information only. No voter register entries, ID numbers or private personal data (see the Data Protection Act, 2019).
6. **We stay neutral.** This is a data project. Analysis should show its methods and avoid partisan framing.

## Getting started

```bash
git clone https://github.com/SankofaLabsKE/kenya-elections-data.git
cd kenya-elections-data
```

## Contributing

We welcome contributions: new datasets, corrections, analysis, documentation and code. Every data contribution goes through review by a maintainer before it is merged.

The short version:

1. Open an issue saying what you plan to add, to avoid duplicate work
2. Fork the repo and add your data under `data/raw/`, with a `.meta.yml` metadata file
3. Include the script used to clean or process it
4. Open a pull request and complete the checklist
5. Automated checks run, then a maintainer reviews against the original source

Please read [CONTRIBUTING.md](CONTRIBUTING.md) in full before submitting data. It explains the metadata requirements, formats, naming conventions and sourcing rules. Look for issues labelled `good first issue` if you are new.

## Metadata

Every data file must be accompanied by a metadata file (`filename.meta.yml`) recording at minimum: title, election year and type, geographic level, boundary version, status (provisional, final or gazetted), source name, document and URL, access date, processing steps, checksum, known issues and contributor. See [CONTRIBUTING.md](CONTRIBUTING.md) for the full template.

## Data sources

Primary sources include:

- Independent Electoral and Boundaries Commission (IEBC), including its predecessors
- Kenya Gazette notices
- Kenya Law (court decisions, election petitions)
- Kenya National Bureau of Statistics (KNBS)
- Parliamentary records
- Published academic datasets

Each dataset's own metadata file gives the exact source.

## Code of conduct

Everyone participating is expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md). Elections are sensitive topics, so please keep discussions respectful and evidence-based.

## Contact

- Questions and ideas: open a [GitHub Discussion](../../discussions)
- Data errors: open an issue using the "data error" template
- Security or privacy concerns: see [SECURITY.md](SECURITY.md)

## Acknowledgements

Thanks to everyone who contributes data, code, and corrections, and to the institutions whose public records make this work possible.
