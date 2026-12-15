"""Bulk reconciliation of generic inventory CSV files."""
import csv
from .analytics import reconcile

FIELDS = ("sku", "opening", "receipts", "issues", "counted")
OUTPUT = ("sku", "expected", "counted", "variance")

def _read_rows(stream):
    reader = csv.DictReader(stream, strict=True)
    try:
        headers = reader.fieldnames
        if not headers or len(set(headers)) != len(headers) or not set(FIELDS).issubset(headers):
            raise ValueError("Missing or duplicate CSV headers")
        for row in reader:
            yield reader.line_num, row
    except csv.Error as exc:
        raise ValueError(f"Invalid CSV: {exc}") from exc


def reconcile_csv(source, destination):
    """Validate all records before creating a new report; never overwrite."""
    records = []
    seen = set()
    with open(source, encoding="utf-8-sig", newline="") as stream:
        for line, row in _read_rows(stream):
            if len(records) >= 100000:
                raise ValueError("CSV exceeds 100000 records")
            if None in row or any(row.get(k) is None for k in FIELDS):
                raise ValueError(f"Malformed row {line}")
            sku = row["sku"].strip()
            if not sku or sku in seen:
                raise ValueError(f"Blank or duplicate SKU at row {line}")
            seen.add(sku)
            try:
                result = reconcile(*(row[k] for k in FIELDS[1:]))
            except ValueError as exc:
                raise ValueError(f"Row {line}: {exc}") from exc
            if sku.lstrip().startswith(("=", "+", "-", "@")) or sku.startswith(("\t", "\r", "\n")):
                sku = "'" + sku
            records.append({"sku": sku, **result})
    with open(destination, "x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=OUTPUT)
        writer.writeheader()
        writer.writerows(records)
    return {"records": len(records)}
