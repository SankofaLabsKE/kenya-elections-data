#!/usr/bin/env python3
"""Convert a table in an image to CSV.

Usage:  python image_to_csv.py INPUT_IMAGE OUTPUT_CSV

Needs:  pip install img2table rapidocr onnxruntime
"""
import argparse
import re
import sys
from pathlib import Path

from img2table.document import Image
from img2table.ocr import RapidOCR


def extract(image_path):
    ocr = RapidOCR()
    # First try tables with ruled borders, then borderless ones.
    for borderless in (False, True):
        tables = Image(image_path).extract_tables(
            ocr=ocr,
            implicit_rows=borderless,
            borderless_tables=borderless,
        )
        if tables:
            return tables
    return []


def snake_case(headers):
    """Turn header cells into unique snake_case names."""
    names = []
    for i, header in enumerate(headers, start=1):
        text = header if isinstance(header, str) else ""
        text = text.replace("%", " percent ").replace("#", " number ")
        # Split camelCase words: "unitPrice" -> "unit Price".
        text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
        base = re.sub(r"[\W_]+", "_", text.lower()).strip("_") or f"column_{i}"
        name, n = base, 2
        while name in names:
            name, n = f"{base}_{n}", n + 1
        names.append(name)
    return names


def main():
    parser = argparse.ArgumentParser(description="Convert an image of a table to CSV.")
    parser.add_argument("input", type=Path, help="path to the image")
    parser.add_argument("output", type=Path, help="path for the CSV file")
    args = parser.parse_args()

    if not args.input.is_file():
        sys.exit(f"Error: image not found: {args.input}")

    tables = extract(args.input)
    if not tables:
        sys.exit("Error: no table found. Try a sharper or larger image.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    for i, table in enumerate(tables, start=1):
        # Extra tables in the same image get _2, _3, ... suffixes.
        path = args.output if i == 1 else args.output.with_name(
            f"{args.output.stem}_{i}{args.output.suffix or '.csv'}")
        # The first row of the table holds the headers.
        df = table.df.iloc[1:]
        df.columns = snake_case(table.df.iloc[0])
        df.to_csv(path, index=False, encoding="utf-8")
        print(f"Saved {path} ({df.shape[0]} data rows, {df.shape[1]} columns)")


if __name__ == "__main__":
    main()