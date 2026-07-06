# json2sheet

Turn any JSON into a clean CSV you can open in Excel or Google Sheets.

One file. No dependencies. Python 3.8+.

## Why

APIs give you JSON. Spreadsheets want rows and columns. Everything in between is
usually a paid converter website with an upload limit. This is the same thing,
free, offline, and yours.

## Install

There is nothing to install. Download `json2sheet.py` and run it.

```bash
curl -O https://raw.githubusercontent.com/thesuperos/json2sheet/main/json2sheet.py
```

## Use

```bash
python3 json2sheet.py data.json            # writes data.csv next to it
python3 json2sheet.py data.json -o out.csv # choose the output name
cat data.json | python3 json2sheet.py -    # pipe in, CSV comes out
python3 json2sheet.py data.json --tsv      # tab-separated instead
```

## What it handles

| JSON shape | What you get |
|---|---|
| `[{...}, {...}]` | one row per object |
| `{"results": [{...}]}` | the list inside becomes the table |
| `{"user": {"name": "Ada"}}` | flattened column `user.name` |
| `{"tags": ["red", "blue"]}` | one cell: `red; blue` |
| `{"order": 7, "items": [{...}, {...}]}` | one row per item, order fields repeated |
| `null`, `true`, `false` | empty cell, `true`, `false` |

Columns are the union of every key seen, in first-seen order — ragged data is fine.

## Test

```bash
python3 test_json2sheet.py
```

## License

MIT — do whatever you want with it.
