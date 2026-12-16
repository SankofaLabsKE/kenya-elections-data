# Contributing to Kenya Elections Data

Thank you for helping. This project is only useful if people can trust the
data, so we are strict about sources and documentation. A maintainer reviews
and approves every data addition.

By contributing you agree to follow our [Code of Conduct](CODE_OF_CONDUCT.md)
and that your contributions are licensed under the project licenses
(MIT for code, CC BY 4.0 for data and docs).

## Ways to help

- Collect and add election datasets
- Clean and standardise data
- Check existing data against original sources and report errors
- Write analysis, notebooks, and documentation
- Improve scripts and validation checks

## Workflow

1. **Open an issue first** using the "Data contribution" template, so we avoid
   duplicate work. Wait for a maintainer to assign it to you.
2. **Fork** the repository and create a branch, e.g. `add-2017-governor-county`.
3. **Add your files** following the rules below.
4. **Open a pull request** and complete the checklist.
5. A maintainer **reviews** against the original source. We may ask for
   changes. Once approved, the maintainer merges.

Nothing is merged to `main` without maintainer approval.

## Folder layout and naming

```
data/raw/<year>/<election_type>/<level>_<description>.<ext>
data/processed/<year>/<election_type>/<level>_<description>.csv
data/reference/        counties, constituencies, wards, parties, crosswalks
scripts/               cleaning scripts, named clean_<year>_<election_type>.py
```

Example: `data/raw/2022/presidential/results_county.pdf`

- Use lowercase and underscores, no spaces.
- `raw/` holds the file exactly as the source published it. **Never edit it.**
- `processed/` must be reproducible from `raw/` using a script in `scripts/`.

## Metadata (required)

Every data file needs a sidecar file with the same name plus `.meta.yml`.
Start from [`docs/metadata_template.yml`](docs/metadata_template.yml).

Required fields: `title`, `election_year`, `election_type`, `geographic_level`,
`boundary_version`, `status`, `source` (name, document, url, accessed_on,
source_license), `original_format`, `processing`, `transformations_script`,
`checksum_sha256`, `known_issues`, `contributor`, `date_contributed`.

Get a checksum with: `sha256sum yourfile.csv`

PRs with missing or incomplete metadata will not be reviewed until fixed.

## Data rules

1. **Cite everything.** Every dataset must name an original, verifiable source:
   IEBC (and predecessors), Kenya Gazette, Kenya Law, KNBS, parliamentary
   records, or a published academic dataset. No unsourced numbers.
2. **Never alter raw data.** Corrections belong in `processed/`, documented in
   the metadata and script.
3. **Standardise formats.** CSV, UTF-8, one header row, `snake_case` column
   names, no merged cells, no totals rows mixed with data rows. Follow the
   schema in `schemas/` for your dataset type once it exists.
4. **Use official codes.** Use IEBC codes for counties, constituencies, and
   wards from `data/reference/` where available.
5. **Handle boundary changes explicitly.** Kenya moved from 210 to 290
   constituencies and from provinces to 47 counties. Always state
   `boundary_version`. Never silently match old and new units; use a
   crosswalk file in `data/reference/`.
6. **Respect the law.** The Data Protection Act, 2019 applies. Do not submit
   voter register entries, ID numbers, or personal data of private
   individuals. Aggregated results and publicly declared candidate details are
   fine.
7. **Check licensing.** Confirm you may share the data. If unsure, link to the
   source in the metadata instead of uploading the file.
8. **Be neutral.** Analysis must show its methods and code, and avoid partisan
   framing.

## Large files (over 50MB)

Do not commit them directly. Either:

- use [Git LFS](https://git-lfs.com) (ask a maintainer to confirm it is enabled), or
- deposit the file on [Zenodo](https://zenodo.org) and put the DOI/link in the
  `source` section of the metadata.

## What reviewers check

- The numbers match the original source (we spot-check rows and totals)
- Metadata is complete and honest about gaps and uncertainty
- Raw files are untouched (checksum matches)
- The script reproduces the processed data
- No personal data, and licensing is clear

## Reporting problems

- Wrong number: open a "Data error" issue with evidence.
- Personal data found: see [SECURITY.md](SECURITY.md); do not post it publicly.

Questions? Use GitHub Discussions.
