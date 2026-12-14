git init -q
mkdir -p .scratch/csv-export
cat > orders.py <<'PY'
import json
import sys


def load(path):
    with open(path) as f:
        return json.load(f)


def list_orders(orders):
    for order in orders:
        print(f"{order['id']}  {order['placed_at']}  {order['total']}")


if __name__ == "__main__":
    list_orders(load(sys.argv[1]))
PY
cat > orders.json <<'JSON'
[
  { "id": 1, "placed_at": "2026-11-02", "total": 40.5 },
  { "id": 2, "placed_at": "2026-12-01", "total": 12 }
]
JSON
cat > .scratch/csv-export/spec.md <<'MD'
## Problem Statement

Shop staff copy the order list into a spreadsheet by hand to report sales. It is slow and they make mistakes.

## Solution

A new `export` command in `orders.py` writes the orders as CSV, optionally limited to a date range, with a totals row at the end.

## User Stories

1. As a shop manager, I want to export all orders as CSV, so that I can open them in a spreadsheet
2. As a shop manager, I want to limit the export to a date range, so that I can report on one month
3. As a shop manager, I want a totals row at the end of the export, so that I can check the sum without a formula

## Implementation Decisions

- `export` is a subcommand beside the current listing, which stays the default.
- The CSV columns are id, placed_at, and total, with a header row.
- The date range is two optional flags, `--from` and `--to`, inclusive, in ISO dates.

## Testing Decisions

- Test through the command line: run `orders.py export` on a fixture file and compare the CSV it prints.

## Out of Scope

- Excel files and any format other than CSV.
MD
