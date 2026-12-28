#!/usr/bin/env python3
"""Extract 2022 presidential results by county from the IEBC declaration form.

Run from the repository root:  python scripts/clean_2022_presidential.py
Needs:  pip install pdfplumber
"""
import csv
import re
from pathlib import Path

import pdfplumber

RAW = Path("data/raw/2022/presidential/county_declaration_of_results.pdf")
OUT = Path("data/processed/2022/presidential")

# As printed in the column headings, in order.
CANDIDATES = ["ODINGA RAILA", "RUTO WILLIAM SAMOEI", "WAIHIGA DAVID MWAURE",
              "WAJACKOYAH GEORGE LUCHIRI"]
# Column edges as a share of page width. The PDF spaces digits unevenly, so
# numbers are rebuilt from characters by column, not by gaps between words.
EDGES = [0.295, 0.385, 0.487, 0.585, 0.684, 0.781, 0.866, 0.94]


def read_rows(pdf):
    """Yield (label, [seven column texts]) for each printed line."""
    for page in pdf.pages:
        for line in page.extract_text_lines(return_chars=True):
            left = page.crop((0, line["top"] - 1, EDGES[0] * page.width, line["bottom"] + 1))
            label = left.extract_text()
            columns = [""] * 7
            for char in line["chars"]:
                x = (char["x0"] + char["x1"]) / 2 / page.width
                if EDGES[0] <= x < EDGES[-1]:
                    column = sum(x >= edge for edge in EDGES[1:-1])
                    columns[column] += char["text"].strip()
            yield " ".join(label.split()), columns


def county_name(printed):
    name = printed.title().replace("'A", "'a")
    return {"Tharaka - Nithi": "Tharaka-Nithi",
            "Elgeyo/Marakwet": "Elgeyo Marakwet"}.get(name, name)


def main():
    counties, national, last = [], None, None
    with pdfplumber.open(RAW) as pdf:
        for label, columns in read_rows(pdf):
            if match := re.fullmatch(r"(\d{3})? ?(.+?) (?:COUNTY )?TOTAL", label):
                last = [int(value.replace(",", "")) for value in columns]
                if match[2] == "NATIONAL":
                    national = last
                else:
                    counties.append((match[1] or "", county_name(match[2]), last))
            elif label.endswith("PERCENTAGE"):
                # Every vote count must reproduce the percentage printed below it.
                for votes, printed in zip(last[1:5], columns[1:5]):
                    percent = 100 * votes / last[5]
                    assert abs(percent - float(printed.rstrip("%"))) < 0.0051, (label, printed)

    codes = [code for code, _, _ in counties]
    assert codes == [f"{n:03d}" for n in range(1, 48)] + [""], codes
    assert national is not None

    names = ["registered_voters", *CANDIDATES, "valid_votes", "rejected_ballots"]
    print("Differences within the form itself:")
    for _, name, row in counties + [("", "National", national)]:
        if gap := row[5] - sum(row[1:5]):
            print(f"  {name}: printed valid votes minus candidates' votes = {gap}")
    for i, name in enumerate(names):
        if gap := national[i] - sum(row[i] for _, _, row in counties):
            print(f"  {name}: printed national total minus counties = {gap}")

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "county_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["county_code", "county_name", "candidate_name", "votes"])
        for code, name, row in counties:
            for candidate, votes in zip(CANDIDATES, row[1:5]):
                writer.writerow([code, name, candidate, votes])
    with open(OUT / "county_turnout.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["county_code", "county_name", "registered_voters",
                         "valid_votes", "rejected_ballots"])
        for code, name, row in counties:
            writer.writerow([code, name, row[0], row[5], row[6]])


if __name__ == "__main__":
    main()
