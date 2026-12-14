"""End-to-end regression tests for the README quick start."""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from openpyxl import Workbook

class QuickStartTests(unittest.TestCase):
    def run_cli(self, *args):
        result = subprocess.run(
            [sys.executable, "-m", "b3toolkit", *map(str, args)],
            capture_output=True, text=True, check=True, timeout=30)
        return json.loads(result.stdout)

    def test_kpis(self):
        for args, expected in [
            (("yield", 960, 1000), 96),
            (("rejection", 5, 100), 5),
            (("productivity", 120, 8), 15),
            (("oee", 480, 420, 0.5, 800, 780), 81.25),
        ]:
            with self.subTest(command=args[0]):
                self.assertAlmostEqual(self.run_cli(*args)["value"], expected)

    def test_inventory(self):
        self.assertEqual(self.run_cli("reconcile", 100, 30, 20, 108),
                         {"expected": "110", "counted": "108", "variance": "-2"})

    def test_downtime(self):
        result = self.run_cli("downtime", 480, 60)
        self.assertEqual(result["run_minutes"], 420)
        self.assertAlmostEqual(result["downtime_percent"], 12.5)
        self.assertAlmostEqual(result["availability_percent"], 87.5)

    def test_synthetic_workbook(self):
        with tempfile.TemporaryDirectory() as directory:
            workbook = Path(directory) / "sample.xlsx"
            report = Path(directory) / "errors.csv"
            book = Workbook()
            book.active["A1"] = "#DIV/0!"
            book.active["A2"] = 42
            book.save(workbook)
            book.close()
            self.assertEqual(self.run_cli("scan", workbook, report), {"stored_errors": 1})
            with report.open(newline="", encoding="utf-8") as stream:
                self.assertEqual(list(csv.reader(stream)),
                    [["sheet", "cell", "stored_error"], ["Sheet", "A1", "#DIV/0!"]])
