import tempfile
import unittest
from decimal import Decimal, localcontext
from pathlib import Path
from zipfile import ZipFile

from openpyxl import Workbook

from b3toolkit.analytics import reconcile
from b3toolkit.batch import reconcile_csv
from b3toolkit.kpi import oee
from b3toolkit.scanner import scan


class ReleaseRegression(unittest.TestCase):
    def test_full_performance_decimal_cycle(self):
        self.assertEqual(oee(1, .3, .1, 3, 3), 30)
        with self.assertRaises(ValueError):
            oee(1, .29999999999999993, .1, 3, 3)

    def test_small_receipt_survives_cancellation(self):
        with localcontext() as context:
            context.prec = 6
            result = reconcile('1e15', '1e-14', '1e15', 0)
            self.assertEqual(Decimal(result['variance']), Decimal('-1e-14'))

    def test_unrepresentable_balance_rejected(self):
        with self.assertRaises(ValueError):
            reconcile(1, '1e-10000000', 0, 1)

    def test_unclosed_csv_quote(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'source.csv'
            dest = source.with_name('report.csv')
            source.write_text('sku,opening,receipts,issues,counted\nA,1,0,0,"1')
            with self.assertRaises(ValueError):
                reconcile_csv(source, dest)
            self.assertFalse(dest.exists())

    def test_inaccurate_worksheet_dimensions(self):
        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / 'original.xlsx'
            modified = original.with_name('modified.xlsx')
            for coordinate in ('B2', 'CW10001'):
                book = Workbook()
                book.active[coordinate] = '#REF!'
                book.save(original)
                book.close()
                with ZipFile(original) as src, ZipFile(modified, 'w') as dst:
                    for name in src.namelist():
                        data = src.read(name)
                        if name == 'xl/worksheets/sheet1.xml':
                            data = data.replace(
                                f'<dimension ref="{coordinate}:{coordinate}"'.encode(),
                                b'<dimension ref="A1:A1"')
                        dst.writestr(name, data)
                if coordinate == 'B2':
                    self.assertEqual(scan(modified), [('Sheet', 'B2', '#REF!')])
                else:
                    with self.assertRaisesRegex(ValueError, 'cell limit'):
                        scan(modified)

    def test_exact_subnormal_with_strict_process_defaults(self):
        from decimal import DefaultContext, Subnormal
        original = DefaultContext.traps[Subnormal]
        try:
            DefaultContext.traps[Subnormal] = True
            tiny = '1e-1000126'
            result = reconcile(tiny, 0, 0, 0)
            self.assertEqual(Decimal(result['expected']), Decimal(tiny))
            self.assertEqual(Decimal(result['variance']), Decimal('-1e-1000126'))
        finally:
            DefaultContext.traps[Subnormal] = original

    def test_extreme_exponents_are_validation_errors(self):
        for value in ('1e-1000127', '1e-999999999999999999999', '1e999999999999999999999'):
            for position in range(4):
                with self.subTest(value=value, position=position):
                    args = [0] * 4
                    args[position] = value
                    with self.assertRaises(ValueError):
                        reconcile(*args)

    def test_csv_underflow_reports_row_without_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input.csv'
            dest = source.with_name('report.csv')
            source.write_text('sku,opening,receipts,issues,counted\nA,0,0,0,1e-1000127\n')
            with self.assertRaisesRegex(ValueError, 'Row 2'):
                reconcile_csv(source, dest)
            self.assertFalse(dest.exists())
