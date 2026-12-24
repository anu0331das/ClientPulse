import unittest
import csv
from forecast import estimates
from research import backtest
from pulse import ROOT


class ForecastTests(unittest.TestCase):
    def setUp(self):
        with (ROOT/'demo.csv').open() as f:
            self.rows=list(csv.DictReader(f))

    def test_line(self):
        self.assertEqual(estimates([1,2,3,4,5,6]),{'Six-week trend':7,'Last value':6,'Four-week mean':4.5})

    def test_gap(self):
        self.assertEqual(len(list(backtest(self.rows))),48)
        self.rows.pop(10)
        self.assertEqual(len(list(backtest(self.rows))),42)

    def test_cutoff(self):
        first=next(backtest(self.rows))
        self.rows[12]['weight']='500'
        changed=next(backtest(self.rows))
        self.assertNotEqual(first.pop('actual_lb'),changed.pop('actual_lb'))
        self.assertEqual(first,changed)
