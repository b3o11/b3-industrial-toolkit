"""Read-only inspection of stored Excel errors; does not calculate formulas."""
from openpyxl import load_workbook
import csv
from zipfile import ZipFile, BadZipFile
from openpyxl.utils.exceptions import InvalidFileException

def validate_archive(path):
    """Reject oversized or encrypted workbook archives before parsing."""
    try:
        with ZipFile(path) as archive:
            entries = archive.infolist()
            if len(entries) > 10000 or sum(e.file_size for e in entries) > 100 * 1024**2:
                raise ValueError("Workbook exceeds archive limits")
            if any(e.flag_bits & 1 for e in entries):
                raise ValueError("Encrypted workbook unsupported")
    except BadZipFile as exc:
        raise ValueError("Invalid workbook archive") from exc

def scan(path):
    validate_archive(path)
    try:
        book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    except (InvalidFileException, KeyError, BadZipFile) as exc:
        raise ValueError("Invalid workbook") from exc
    try:
        for sheet in book:
            if (sheet.max_row or 0) * (sheet.max_column or 0) > 1000000:
                raise ValueError("Workbook exceeds worksheet cell limit")
        return [(sheet.title, cell.coordinate, cell.value) for sheet in book for row in sheet.iter_rows() for cell in row if cell.data_type == 'e']
    finally:
        book.close()

def report(rows, path):
    def safe(value):
        value = str(value)
        return "'" + value if value.startswith(("\t", "\r", "\n")) or value.lstrip().startswith(('=', '+', '-', '@')) else value
    with open(path, 'x', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['sheet', 'cell', 'stored_error'])
        writer.writerows([safe(v) for v in row] for row in rows)
