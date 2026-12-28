#!/usr/bin/env python3
"""Extract 2013 Governor results (all candidates) from the IEBC election data report.

Run from the repository root:  python scripts/clean_2013_governor.py
Needs:  pip install pdfplumber
"""
import csv
import re
from pathlib import Path

import pdfplumber

RAW = Path("data/raw/2013/governor/county_election_data.pdf")
OUT = Path("data/processed/2013/governor/county_results.csv")
PAGES = range(232, 244)  # PDF page numbers, not the printed ones
NATIONAL_TOTAL = 12_162_733


def number(text):
    return int(text.replace(",", ""))


def main():
    rows, county = [], []
    totals_seen = 0
    edges = None
    previous = None
    split_row = []  # a row whose votes fell onto the next page
    with pdfplumber.open(RAW) as pdf:
        for page in PAGES:
            sheet = pdf.pages[page - 1]
            for table in sheet.find_tables():
                for row in table.rows:
                    boxes = [b for b in row.cells if b]
                    top = min(b[1] for b in boxes)
                    bottom = max(b[3] for b in boxes)
                    # Read every row with the column edges of a normal row,
                    # because a few rows are drawn with broken cells.
                    if len(boxes) == 6:
                        edges = [(b[0], b[2]) for b in boxes]
                    columns = edges or [(b[0], b[2]) for b in boxes]
                    cells = [sheet.crop((x0, top, x1, bottom)).extract_text() for x0, x1 in columns]
                    cells = [" ".join(c.split()) for c in cells]
                    # A few candidate rows have a blank county code or name.
                    if county and len(cells) == 6 and cells[2].isdigit() and cells[3]:
                        cells[0] = cells[0] or county[-1]["county_code"]
                        cells[1] = cells[1] or county[-1]["county_name"]
                    cells = [c for c in cells if c]
                    # Overlapping table rows can read the same line twice.
                    if cells and cells == previous:
                        continue
                    previous = cells
                    if len(cells) == 5 and cells[0].isdigit():
                        split_row = cells
                        continue
                    if split_row and len(cells) == 1:
                        cells, split_row = split_row + cells, []
                    if not cells or not re.fullmatch(r"[\d,]*\d", cells[-1]):
                        continue
                    if "TOTAL" in " ".join(cells) or len(cells) == 1:  # some totals have no label
                        votes = number(cells[-1])
                        if not county:  # the grand total line
                            continue
                        found = sum(r["votes"] for r in county)
                        # The report itself is wrong for Uasin Gishu: its two rows add
                        # to 281,594 but it prints 281,585. Rows are kept as printed.
                        known = county[0]["county_code"] == "027" and (found, votes) == (281594, 281585)
                        if found != votes and not known:
                            raise SystemExit(f"Page {page}: rows add to {found}, report says {votes}")
                        rows += county
                        county = []
                        totals_seen += 1
                        continue
                    if len(cells) != 6:
                        raise SystemExit(f"Page {page}: unexpected row {cells}")
                    code, county_name, _, candidate, party, votes = cells
                    county.append({
                        "county_code": code.zfill(3),
                        "county_name": re.sub(r"[A-Za-z']+", lambda m: m[0].capitalize(), county_name),
                        "candidate_name": candidate,
                        "party_as_printed": party,
                        "votes": number(votes),
                    })

    total = sum(r["votes"] for r in rows)
    if county or totals_seen != 47 or total != NATIONAL_TOTAL + 9:  # the Uasin Gishu error above
        raise SystemExit(f"Check failed: {totals_seen} counties, {total} votes")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} rows, {totals_seen} counties, {total:,} votes to {OUT}")


if __name__ == "__main__":
    main()
