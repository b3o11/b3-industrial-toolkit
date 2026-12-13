import unittest, tempfile, subprocess, sys, json
from pathlib import Path
from openpyxl import load_workbook
from b3toolkit.analytics import reconcile, downtime, export_excel

class Analytics(unittest.TestCase):
    def test_balanced(self): self.assertEqual(reconcile(10,5,3,12)['variance'],'0')
    def test_shortage(self): self.assertEqual(reconcile(10,5,3,11)['variance'],'-1')
    def test_surplus(self): self.assertEqual(reconcile(10,5,3,13)['variance'],'1')
    def test_decimal(self): self.assertEqual(reconcile('.1','.2',0,'.3')['variance'],'0.0')
    def test_negative(self):
        with self.assertRaises(ValueError): reconcile(-1,0,0,0)
    def test_overissue(self):
        with self.assertRaises(ValueError): reconcile(1,0,2,0)
    def test_nan(self):
        with self.assertRaises(ValueError): reconcile('NaN',0,0,0)
    def test_downtime(self): self.assertEqual(downtime(100,25)['availability_percent'],75)
    def test_excess_downtime(self):
        with self.assertRaises(ValueError): downtime(10,11)
    def test_zero_planned(self):
        with self.assertRaises(ValueError): downtime(0,0)
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'report.xlsx'; export_excel([('=1+1',reconcile(10,0,0,9))],p)
            b=load_workbook(p); self.assertEqual(b.active['A2'].data_type,'s'); self.assertEqual(b.active['D2'].value,'-1'); b.close()
            with self.assertRaises(FileExistsError): export_excel([],p)
    def test_cli(self):
        r=subprocess.run([sys.executable,'-m','b3toolkit','reconcile','10','2','1','11'],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(r.stdout)['variance'],'0')
    def test_cli_invalid(self):
        r=subprocess.run([sys.executable,'-m','b3toolkit','downtime','10','20'],capture_output=True,text=True)
        self.assertEqual(r.returncode,2)
