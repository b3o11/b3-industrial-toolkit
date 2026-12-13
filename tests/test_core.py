import unittest
from b3toolkit import kpi, analytics

class CoreTests(unittest.TestCase):
    def test_yield(self):
        self.assertEqual(kpi.material_yield(96,100),96)
    def test_rejection(self):
        self.assertEqual(kpi.rejection_rate(5,100),5)
    def test_productivity(self):
        self.assertEqual(kpi.productivity(100,5),20)
    def test_oee(self):
        self.assertAlmostEqual(kpi.oee(100,80,1,60,54),54)
    def test_invalid(self):
        for n,d in [(1,0),(-1,2),(float('nan'),2),(3,2)]:
            with self.subTest(n=n,d=d), self.assertRaises(ValueError):
                kpi.material_yield(n,d)
    def test_reconcile(self):
        self.assertEqual(analytics.reconcile('10.1','2.2','1.1','11')['variance'],'-0.2')
    def test_downtime(self):
        self.assertEqual(analytics.downtime(100,20)['availability_percent'],80)
    def test_overissue(self):
        with self.assertRaises(ValueError):
            analytics.reconcile(1,0,2,0)
