import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from openpyxl import Workbook
from b3toolkit.kpi import oee
from b3toolkit.scanner import scan
class Stable(unittest.TestCase):
    def test_negative_total(self):
        with self.assertRaises(ValueError): oee(100,80,1,-1,0)
    def test_nan_total(self):
        with self.assertRaises(ValueError): oee(100,80,1,float('nan'),0)
    def test_sheet_limit(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'test.xlsx'
            w=Workbook(); w.active.cell(10001,101,'x'); w.save(p); w.close()
            with self.assertRaisesRegex(ValueError,'cell limit'): scan(p)
