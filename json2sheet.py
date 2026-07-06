#!/usr/bin/env python3
"""json2sheet — turn any JSON into a clean CSV you can open in Excel or Google Sheets.

No dependencies. One file. Python 3.8+.

Usage:
    python3 json2sheet.py data.json                # writes data.csv
    python3 json2sheet.py data.json -o out.csv     # choose output name
    cat data.json | python3 json2sheet.py -        # read from stdin, write to stdout
    python3 json2sheet.py data.json --sep " / "    # change the nested-key separator
    python3 json2sheet.py data.json --tsv          # tab-separated output

What it does:
    - Nested objects are flattened: {"user": {"name": "Ada"}} -> column "user.name"
    - A top-level list becomes rows; a single object becomes one row
    - Lists of scalars inside a record are joined with "; "
    - Lists of objects inside a record are expanded into extra rows (one per item)
    - Columns are the union of all keys, in first-seen order
"""

import argparse
import csv
import io
import json
import sys


def flatten(obj, sep=".", prefix=""):
    """Flatten one record (dict) into {flat_key: value}. Lists of dicts are
    returned separately so the caller can expand them into rows."""
    flat = {}
    expansions = []  # (flat_key, list_of_dicts)
    if not isinstance(obj, dict):
        return {prefix or "value": _scalar(obj)}, expansions
    for key, val in obj.items():
        full = f"{prefix}{sep}{key}" if prefix else str(key)
        if isinstance(val, dict):
            sub, sub_exp = flatten(val, sep, full)
            flat.update(sub)
            expansions.extend(sub_exp)
        elif isinstance(val, list):
            if val and all(isinstance(v, dict) for v in val):
                expansions.append((full, val))
            else:
                flat[full] = "; ".join(_scalar(v) for v in val)
        else:
            flat[full] = _scalar(val)
    return flat, expansions


def _scalar(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return str(v)


def record_to_rows(record, sep="."):
    """One JSON record -> one or more flat rows (lists of dicts expand)."""
    flat, expansions = flatten(record, sep)
    if not expansions:
        return [flat]
    rows = []
    key, items = expansions[0]
    for item in items:
        for item_flat in record_to_rows(item, sep):
            row = dict(flat)
            for k, v in item_flat.items():
                row[f"{key}{sep}{k}"] = v
            for other_key, other_items in expansions[1:]:
                row[other_key] = json.dumps(other_items, ensure_ascii=False)
            rows.append(row)
    return rows


def json_to_rows(data, sep="."):
    if isinstance(data, list):
        records = data
    elif isinstance(data, dict):
        # If the dict has exactly one key whose value is a list of dicts,
        # treat that list as the table (common API shape: {"results": [...]}).
        if len(data) == 1:
            only = next(iter(data.values()))
            if isinstance(only, list) and only and all(isinstance(v, dict) for v in only):
                records = only
            else:
                records = [data]
        else:
            records = [data]
    else:
        records = [data]

    rows = []
    for rec in records:
        rows.extend(record_to_rows(rec, sep))

    # Union of columns, first-seen order.
    columns = []
    seen = set()
    for row in rows:
        for k in row:
            if k not in seen:
                seen.add(k)
                columns.append(k)
    return columns, rows


def write_csv(columns, rows, out, delimiter=","):
    writer = csv.DictWriter(out, fieldnames=columns, delimiter=delimiter,
                            extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in columns})


def main(argv=None):
    p = argparse.ArgumentParser(description="Turn any JSON into a clean CSV.")
    p.add_argument("input", help="JSON file, or - for stdin")
    p.add_argument("-o", "--output", help="output file (default: input name with .csv, or stdout for stdin)")
    p.add_argument("--sep", default=".", help="separator for nested keys (default: .)")
    p.add_argument("--tsv", action="store_true", help="tab-separated output")
    args = p.parse_args(argv)

    if args.input == "-":
        raw = sys.stdin.read()
    else:
        with open(args.input, encoding="utf-8") as f:
            raw = f.read()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        sys.exit(f"json2sheet: not valid JSON — {e}")

    columns, rows = json_to_rows(data, args.sep)
    delim = "\t" if args.tsv else ","

    if args.output:
        dest = args.output
    elif args.input == "-":
        dest = None
    else:
        ext = ".tsv" if args.tsv else ".csv"
        dest = args.input.rsplit(".", 1)[0] + ext

    if dest:
        with open(dest, "w", encoding="utf-8", newline="") as f:
            write_csv(columns, rows, f, delim)
        print(f"Wrote {len(rows)} rows x {len(columns)} columns -> {dest}", file=sys.stderr)
    else:
        buf = io.StringIO()
        write_csv(columns, rows, buf, delim)
        sys.stdout.write(buf.getvalue())


if __name__ == "__main__":
    main()
