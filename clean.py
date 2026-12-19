#!/usr/bin/env python3
"""Robust CSV-to-JSON cleaner: streams a CSV file, emits JSON records.

Handles quoted fields, embedded commas/newlines, escaped quotes, BOM,
ragged rows (short rows padded, extra columns kept as _extra), blank-line
skipping, and header normalization (trim + lowercase + collapse spaces).
"""
import csv, io, json, sys

def normalize_header(h: str) -> str:
    return " ".join(h.strip().lstrip("\ufeff").split()).lower()

def clean(stream) -> list[dict]:
    rows = [r for r in csv.reader(stream) if any(c.strip() for c in r)]
    if not rows:
        return []
    header = [normalize_header(c) for c in rows[0]]
    out = []
    for row in rows[1:]:
        rec = {}
        for i, col in enumerate(header):
            rec[col] = row[i].strip() if i < len(row) else None
        if len(row) > len(header):
            extra = [c.strip() for c in row[len(header):]]
            while extra and extra[-1] == "":
                extra.pop()  # trailing empty fields are ragged noise, not data
            if extra:
                rec["_extra"] = extra
        out.append(rec)
    return out

def main() -> None:
    src = sys.argv[1] if len(sys.argv) > 1 else sys.stdin
    stream = io.TextIOWrapper(open(src, "rb"), encoding="utf-8-sig") if src != sys.stdin else sys.stdin
    json.dump(clean(stream), sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")

if __name__ == "__main__":
    main()
