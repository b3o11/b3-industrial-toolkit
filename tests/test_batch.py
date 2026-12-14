import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from b3toolkit.batch import reconcile_csv

class BatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name) / "input.csv"
        self.output = Path(self.tmp.name) / "report.csv"

    def write(self, rows):
        self.source.write_text("sku,opening,receipts,issues,counted\n" + rows, encoding="utf-8")

    def test_valid(self):
        self.write("A,100,30,20,108\nB,12.5,7.5,3,16.5\n")
        self.assertEqual(reconcile_csv(self.source, self.output), {"records": 2})
        with self.output.open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(rows[0]["variance"], "-2")
        self.assertEqual(rows[1]["variance"], "-0.5")

    def test_invalid_rows(self):
        for data in ("A,1,0,0,1\nA,1,0,0,1\n", "A,-1,0,0,1\n",
                     "A,1,0,2,0\n", "A,1,0,0\n", ",1,0,0,1\n",
                     "A,NaN,0,0,1\n"):
            with self.subTest(data=data):
                self.write(data)
                with self.assertRaises(ValueError):
                    reconcile_csv(self.source, self.output)
                self.assertFalse(self.output.exists())

    def test_missing_header(self):
        self.source.write_text("sku,counted\nA,1\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            reconcile_csv(self.source, self.output)
        self.assertFalse(self.output.exists())

    def test_no_overwrite(self):
        self.write("A,1,0,0,1\n")
        self.output.write_text("original", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            reconcile_csv(self.source, self.output)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "original")

    def test_formula_escape(self):
        self.write("=1+1,1,0,0,1\n")
        reconcile_csv(self.source, self.output)
        with self.output.open(newline="", encoding="utf-8") as stream:
            self.assertEqual(next(csv.DictReader(stream))["sku"], "'=1+1")

    def test_cli(self):
        self.write("A,1,0,0,1\n")
        result = subprocess.run([sys.executable, "-m", "b3toolkit",
            "reconcile-csv", str(self.source), str(self.output)],
            capture_output=True, text=True, check=True, timeout=30)
        self.assertEqual(json.loads(result.stdout), {"records": 1})
