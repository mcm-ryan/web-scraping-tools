#!/usr/bin/env python3
"""
Excel to CSV converter - Core module.

This module provides functionality to convert Excel (.xlsx) files to CSV format
with various customization options for quoting, encoding, and data cleaning.
"""

import argparse
import csv
import sys
from pathlib import Path
from typing import Union, Dict, Optional

import pandas as pd


def normalize_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert any datetime-like columns to ISO 8601 strings."""
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M:%S").replace("NaT", "")
    return df


def strip_newlines(df: pd.DataFrame, replacement: str = " ") -> pd.DataFrame:
    """Replace embedded CR/LF in object (text) columns only."""
    obj_cols = df.select_dtypes(include=["object"]).columns
    if len(obj_cols):
        df[obj_cols] = df[obj_cols].replace(
            {r"\r\n|\r|\n": replacement, r"\t": "    "}, regex=True
        )
    return df


def trim_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Trim leading/trailing whitespace from text columns."""
    obj_cols = df.select_dtypes(include=["object"]).columns
    for col in obj_cols:
        df[col] = (
            df[col]
            .astype("object")
            .map(lambda x: x.strip() if isinstance(x, str) else x)
        )
    return df


def read_sheet(
    path: Path, sheet: Optional[Union[str, int]], as_text: bool
) -> Union[pd.DataFrame, Dict[str, pd.DataFrame]]:
    """Read Excel sheet(s) with proper handling of data types."""
    # Using openpyxl engine ensures good compatibility with .xlsx
    if as_text:
        # Preserve leading zeros etc. by reading everything as string
        df = pd.read_excel(path, sheet_name=sheet, dtype=str, engine="openpyxl")
    else:
        df = pd.read_excel(path, sheet_name=sheet, engine="openpyxl")

    # Replace NaNs with empty string so CSV has clean blanks, not "nan"
    if isinstance(df, dict):
        for k in df:
            df[k] = df[k].where(df[k].notna(), "")
        return df
    else:
        return df.where(df.notna(), "")


def to_csv(
    df: pd.DataFrame,
    out_path: Path,
    delimiter: str = ",",
    quoting: str = "all",
    encoding: str = "utf-8-sig",
    line_terminator: str = "\r\n",
) -> None:
    """Export DataFrame to CSV with specified options."""
    quoting_map = {
        "all": csv.QUOTE_ALL,
        "minimal": csv.QUOTE_MINIMAL,
        "nonnumeric": csv.QUOTE_NONNUMERIC,
        "none": csv.QUOTE_NONE,
    }
    q = quoting_map[quoting]

    # If user sets quoting=none, make sure there is an escapechar
    kwargs = {}
    if q == csv.QUOTE_NONE:
        kwargs["escapechar"] = "\\"
        kwargs["doublequote"] = False  # rely on escapechar

    # Handle pandas version compatibility for line terminator parameter
    try:
        df.to_csv(
            out_path,
            index=False,
            sep=delimiter,
            quoting=q,
            encoding=encoding,
            lineterminator=line_terminator,
            **kwargs,
        )
    except TypeError as e:
        if "lineterminator" in str(e):
            # Try with older parameter name
            df.to_csv(
                out_path,
                index=False,
                sep=delimiter,
                quoting=q,
                encoding=encoding,
                line_terminator=line_terminator,
                **kwargs,
            )
        else:
            raise


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    p = argparse.ArgumentParser(
        description="Convert Excel (.xlsx) to CSV/TSV with robust quoting and optional cleaning."
    )
    p.add_argument("input", type=Path, help="Path to .xlsx file")
    p.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output CSV path (or directory if --all-sheets)",
    )
    p.add_argument(
        "-s",
        "--sheet",
        help="Sheet name or index (0-based). Omit to use the first sheet.",
    )
    p.add_argument(
        "--all-sheets", action="store_true", help="Export each sheet to its own CSV"
    )
    p.add_argument(
        "--delimiter",
        default=",",
        help="Field delimiter (default: ','). Use '\\t' for TSV.",
    )
    p.add_argument(
        "--quoting",
        choices=["all", "minimal", "nonnumeric", "none"],
        default="all",
        help="CSV quoting strategy (default: all)",
    )
    p.add_argument(
        "--encoding",
        default="utf-8-sig",
        help="File encoding (default: utf-8-sig for Excel compatibility)",
    )
    p.add_argument(
        "--line-terminator",
        default="\\r\\n",
        help="Line terminator (default: \\r\\n for Windows/Excel friendliness)",
    )
    p.add_argument(
        "--no-strip-newlines",
        action="store_true",
        help="Disable stripping embedded CR/LF within cells (enabled by default)",
    )
    p.add_argument(
        "--trim",
        action="store_true",
        help="Trim leading/trailing whitespace from text cells",
    )
    p.add_argument(
        "--iso-dates",
        action="store_true",
        help="Normalize datetime columns to ISO 8601 strings",
    )
    p.add_argument(
        "--as-text",
        action="store_true",
        help="Read all cells as text to preserve formatting/leading zeros",
    )
    return p


def validate_args(args) -> None:
    """Validate command line arguments."""
    if not args.input.exists():
        print(f"Input not found: {args.input}", file=sys.stderr)
        sys.exit(1)


def get_sheet_parameter(args):
    """Determine which sheet to read based on arguments."""
    if args.all_sheets and not args.sheet:
        return None
    elif isinstance(args.sheet, str) and args.sheet.isdigit():
        return int(args.sheet)
    else:
        return args.sheet


def process_dataframe(df: pd.DataFrame, args) -> pd.DataFrame:
    """Apply processing options to DataFrame."""
    if args.iso_dates:
        df = normalize_dates(df)
    if not args.no_strip_newlines:
        df = strip_newlines(df)
    if args.trim:
        df = trim_whitespace(df)
    # Ensure any remaining NaNs are empty
    df = df.where(df.notna(), "")
    return df


def process_all_sheets(data: dict, args, delimiter: str, line_terminator: str) -> None:
    """Process and save all sheets to separate CSV files."""
    if not args.output:
        print(
            "When using --all-sheets, please supply --output as a directory.",
            file=sys.stderr,
        )
        sys.exit(2)
    args.output.mkdir(parents=True, exist_ok=True)
    if not isinstance(data, dict):
        print("Expected multiple sheets but read a single sheet.", file=sys.stderr)
        sys.exit(3)
    for sheet_name, df in data.items():
        out = args.output / f"{Path(args.input).stem}__{sheet_name}.csv"
        df = process_dataframe(df, args)
        to_csv(df, out, delimiter, args.quoting, args.encoding, line_terminator)
        print(f"Wrote {out}")


def process_single_sheet(data, args, delimiter: str, line_terminator: str) -> None:
    """Process and save a single sheet to CSV file."""
    if isinstance(data, dict):
        # If user supplied a specific sheet but got dict, pick the first
        # (or they didn't supply a sheet; we take the first)
        first_sheet = next(iter(data.keys()))
        df = data[first_sheet]
    else:
        df = data

    df = process_dataframe(df, args)
    out = args.output if args.output else args.input.with_suffix(".csv")
    to_csv(df, out, delimiter, args.quoting, args.encoding, line_terminator)
    print(f"Wrote {out}")


def main() -> None:
    """Main entry point for the xlsx-to-csv command-line tool."""
    parser = create_parser()
    args = parser.parse_args()

    validate_args(args)

    delimiter = "\t" if args.delimiter == "\\t" else args.delimiter
    line_terminator = args.line_terminator.encode("utf-8").decode("unicode_escape")

    sheet_param = get_sheet_parameter(args)
    data = read_sheet(args.input, sheet_param, args.as_text)

    if args.all_sheets:
        process_all_sheets(data, args, delimiter, line_terminator)
    else:
        process_single_sheet(data, args, delimiter, line_terminator)


if __name__ == "__main__":
    main()
