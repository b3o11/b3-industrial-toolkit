"""Generic inventory and downtime analytics, using synthetic or user-supplied data."""
from decimal import Context, Decimal, DecimalException, Inexact, InvalidOperation, Overflow, localcontext
from .kpi import fraction

def quantity(value):
    try:
        result = Decimal(str(value))
    except DecimalException as exc:
        raise ValueError('Invalid quantity') from exc
    if not result.is_finite() or result < 0 or result > Decimal('1e15'):
        raise ValueError('Quantity must be finite, nonnegative and at most 1e15')
    return result

def reconcile(opening, receipts, issues, counted):
    opening, receipts, issues, counted = map(quantity, (opening, receipts, issues, counted))
    # Bound work for extreme exponents and never silently round a balance.
    # Exact subnormals are valid even when the host traps Subnormal.
    context = Context(prec=128, Emin=-999999, Emax=999999, clamp=0,
                      traps=[InvalidOperation, Overflow, Inexact])
    with localcontext(context):
        try:
            expected = opening + receipts - issues
            variance = counted - expected
        except DecimalException as exc:
            raise ValueError('Reconciliation exceeds supported precision') from exc
    if expected < 0:
        raise ValueError('Issues exceed available stock')
    return {'expected': str(expected), 'counted': str(counted), 'variance': str(variance)}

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
