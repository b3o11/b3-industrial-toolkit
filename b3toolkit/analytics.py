"""Generic inventory and downtime analytics, using synthetic or user-supplied data."""
from decimal import Decimal, InvalidOperation
from .kpi import fraction

def quantity(value):
    try:
        result = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError('Invalid quantity') from exc
    if not result.is_finite() or result < 0 or result > Decimal('1e15'):
        raise ValueError('Quantity must be finite, nonnegative and at most 1e15')
    return result

def reconcile(opening, receipts, issues, counted):
    opening, receipts, issues, counted = map(quantity, (opening, receipts, issues, counted))
    expected = opening + receipts - issues
    if expected < 0:
        raise ValueError('Issues exceed available stock')
    return {'expected': str(expected), 'counted': str(counted), 'variance': str(counted - expected)}

def downtime(planned, stopped):
    rate = fraction(stopped, planned)
    return {'run_minutes': planned - stopped, 'downtime_percent': 100 * rate, 'availability_percent': 100 * (1-rate)}

def export_excel(rows, path):
    from openpyxl import Workbook
    book = Workbook()
    sheet = book.active
    sheet.title = 'Inventory reconciliation'
    sheet.append(['SKU', 'Expected', 'Counted', 'Variance'])
    for sku, result in rows:
        sheet.append([str(sku), result['expected'], result['counted'], result['variance']])
        for cell in sheet[sheet.max_row]:
            cell.data_type = 's'
    try:
        with open(path, 'xb') as stream:
            book.save(stream)
    finally:
        book.close()
