import unittest
from datetime import date
from features import compute, WEEK


def logs():
    return [dict(id='X',week=str(date(2026,10,5)+WEEK*i),exercise='squat',
                 weight=100+5*i,reps=6,sleep=6+i/10,done=3,planned=3) for i in range(8)]


class Analysis(unittest.TestCase):
    def test_trend(self):
        f=compute(logs())[-1]['features']
        self.assertAlmostEqual(f['mean_lb_4w'],153)
        self.assertAlmostEqual(f['slope_lb_week'],6)
        self.assertAlmostEqual(f['sd_lb_4w'],60**.5)
        self.assertAlmostEqual(f['sleep_r'],1)
        self.assertEqual(f['top_set_lb_reps'],810)
        self.assertEqual(f['screen'],'Rising')

    def test_flat(self):
        rows=logs()
        for r in rows:
            r['weight']=100
        f=compute(rows)[-1]['features']
        self.assertEqual(f['screen'],'Possible plateau')
        self.assertIsNone(f['sleep_r'])
        rows[-1]['reps']=7
        self.assertIsNone(compute(rows)[-1]['features']['block_pct'])

    def test_missing(self):
        rows=logs()
        rows.pop(-2)
        f=compute(rows)[-1]['features']
        for k in ['mean_lb_4w','change_pct','block_pct','sd_lb_4w']:
            self.assertIsNone(f[k])
        self.assertEqual(f['reported_4w'],3)

    def test_cutoff(self):
        expected=compute(logs()[:6])[-1]['features']
        rows=logs()
        rows[6]['weight']=300
        self.assertEqual(compute(rows)[5]['features'],expected)

    def test_attendance(self):
        rows=logs()
        rows[-1]['done']=1
        rows[-2]['done']=1
        rows.append(dict(rows[-1],exercise='bench',weight=60))
        f=compute(rows)[-2]['features']
        self.assertAlmostEqual(f['attendance_4w'],8/12)
        self.assertIsNone(f['block_pct'])
        self.assertEqual(rows[-1]['features']['sets_4w'],1)
