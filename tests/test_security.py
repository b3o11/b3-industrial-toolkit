import tempfile, unittest, csv
from pathlib import Path
from zipfile import ZipFile
from openpyxl import load_workbook
from b3toolkit.scanner import scan, report, validate_archive
from b3toolkit.analytics import export_excel

class Security(unittest.TestCase):
    def test_invalid_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.xlsx'; p.write_text('not zip')
            with self.assertRaises(ValueError): scan(p)
    def test_missing_workbook(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.xlsx'
            with ZipFile(p,'w') as z: z.writestr('junk','junk')
            with self.assertRaises(ValueError): scan(p)
    def test_archive_entry_limit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'large.xlsx'
            with ZipFile(p,'w') as z:
                for i in range(10001): z.writestr(str(i),'')
            with self.assertRaises(ValueError): validate_archive(p)
    def test_csv_control_prefixes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'out.csv'; values=['\tfoo','\rfoo','\nfoo','  =1','+1','-1','@x']
            report([(v,'A1','#REF!') for v in values],p)
            with p.open(newline='') as f: rows=list(csv.reader(f))[1:]
            self.assertEqual([r[0] for r in rows],["'"+v for v in values])
    def test_all_excel_fields_literal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'out.xlsx'; export_excel([('=1',dict(expected='=2',counted='=3',variance='=4'))],p)
            b=load_workbook(p)
            try: self.assertEqual([c.data_type for c in b.active[2]],['s']*4)
            finally: b.close()
