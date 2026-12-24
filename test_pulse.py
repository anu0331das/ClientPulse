import io
import unittest
from pulse import ROOT, HEADER, connect, ingest, report, date


class Pipeline(unittest.TestCase):
    def setUp(self):
        self.db = connect(':memory:')
        self.addCleanup(self.db.close)

    def load(self, *lines):
        return ingest(self.db, io.StringIO('\n'.join([','.join(HEADER), *lines])))

    def test_demo(self):
        data = (ROOT/'demo.csv').read_text()
        ingest(self.db, io.StringIO(data), True)
        self.assertEqual(self.db.execute('select count(*) from clients').fetchone()[0], 0)
        result = ingest(self.db, io.StringIO(data))
        self.assertEqual([v['new'] for v in result.values()], [48,96])
        self.assertEqual(ingest(self.db, io.StringIO(data))['lifts']['unchanged'], 96)
        rows = report(self.db, date(2026,12,21))
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0], ('C01',4,11,12,0))

    def test_conflict_rollback(self):
        self.load('C1,2026-12-21,Squat,100,5,2,3,7,4')
        with self.assertRaises(ValueError):
            self.load('C2,2026-12-21,,,,0,3,,','C1,2026-12-21,Squat,105,5,2,3,7,4')
        self.assertEqual(self.db.execute('select count(*) from clients').fetchone()[0],1)

    def test_week(self):
        with self.assertRaises(ValueError):
            self.load('C1,2026-12-21,Squat,100,5,2,3,7,4','c1,2026-12-21,Bench,70,5,2,3,6,4')

    def test_gaps(self):
        self.load('C1,2026-11-23,,,,3,3,,','C1,2026-12-07,,,,0,3,,',
                  'C1,2026-12-14,,,,0,0,,','C1,2026-12-21,,,,4,3,,')
        self.assertEqual(report(self.db,date(2026,12,21)), [('C1',3,3,6,1)])

    def test_invalid(self):
        for row in ['C1,2026-12-22,,,,0,3,,','C1,2026-12-21,Squat,100,5,0,3,,',
                    'C1,2026-12-21,,,,2,3,7,6']:
            with self.assertRaises(ValueError):
                self.load(row)
