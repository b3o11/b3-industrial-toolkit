import unittest, subprocess, sys, json
from b3toolkit import __version__
class Release(unittest.TestCase):
    def cli(self,*args):
        return subprocess.run([sys.executable,'-m','b3toolkit',*args],capture_output=True,text=True)
    def test_version(self): self.assertEqual(self.cli('--version').stdout.strip(),__version__)
    def test_help(self): self.assertEqual(self.cli('--help').returncode,0)
    def test_yield(self): self.assertEqual(json.loads(self.cli('yield','96','100').stdout)['value'],96)
    def test_invalid(self): self.assertEqual(self.cli('yield','101','100').returncode,2)
    def test_missing(self): self.assertEqual(self.cli().returncode,2)
