import unittest
import tempfile
from pathlib import Path
from openpyxl import Workbook
from b3toolkit.kpi import *
from b3toolkit.scanner import scan, report

class KPI(unittest.TestCase):
    def test_yield(self): self.assertEqual(material_yield(96,100),96)
    def test_rejection(self): self.assertEqual(rejection_rate(5,100),5)
    def test_productivity(self): self.assertEqual(productivity(100,5),20)
    def test_oee(self): self.assertAlmostEqual(oee(100,80,1,60,54),54)
    def test_zero_output(self): self.assertEqual(oee(100,0,1,0,0),0)
    def test_zero_denominator(self):
        with self.assertRaises(ValueError): productivity(1,0)
    def test_negative(self):
        with self.assertRaises(ValueError): productivity(-1,1)
    def test_nan(self):
        with self.assertRaises(ValueError): productivity(float('nan'),1)
    def test_infinity(self):
        with self.assertRaises(ValueError): productivity(1,float('inf'))
    def test_excess_yield(self):
        with self.assertRaises(ValueError): material_yield(101,100)
    def test_excess_reject(self):
        with self.assertRaises(ValueError): rejection_rate(2,1)
    def test_excess_run(self):
        with self.assertRaises(ValueError): oee(1,2,1,1,1)
    def test_excess_good(self):
        with self.assertRaises(ValueError): oee(10,10,1,1,2)
    def test_excess_performance(self):
        with self.assertRaises(ValueError): oee(10,10,2,10,10)
    def test_invalid_cycle(self):
        with self.assertRaises(ValueError): oee(10,10,0,1,1)
    def test_good_without_total(self):
        with self.assertRaises(ValueError): oee(10,10,1,0,1)

class Scanner(unittest.TestCase):
    def test_stored_error(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.xlsx'; w=Workbook(); w.active['A1']='#REF!'; w.active['A2']='=1/0'; w.save(p); w.close()
            self.assertEqual(scan(p), [('Sheet','A1','#REF!')])
    def test_csv_escape(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'out.csv'; report([('=1','A1','#REF!')],p); self.assertIn("'=1",p.read_text())
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'out.csv'; p.write_text('original')
            with self.assertRaises(FileExistsError): report([],p)
            self.assertEqual(p.read_text(),'original')
