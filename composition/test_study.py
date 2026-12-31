from pathlib import Path
import json, unittest
from cohort import sets,targets

class Checks(unittest.TestCase):
    def test_joins(self):
        a=json.loads(Path('audit.json').read_text())
        self.assertEqual(list(a),list('GHIJ'))
        for counts in a.values():
            self.assertEqual(list(counts.values()),sorted(counts.values(),reverse=True))
        self.assertEqual(sum(x['full'] for x in a.values()),11041)
        self.assertEqual(a['J']['full'],2249)
    def test_features(self):
        previous=set()
        for inputs in sets.values():
            self.assertTrue(previous<set(inputs))
            self.assertTrue(set(inputs).isdisjoint(targets+['SEQN','psu','stratum','cycle','survey_weight']))
            previous=set(inputs)
    def test_selection(self):
        for r in json.loads(Path('results.json').read_text()).values():
            for panel in r['stats'].values():
                m=panel['models']
                self.assertEqual(len(m),5)
                self.assertEqual(panel['selected'],min(m,key=lambda k:m[k]['cv']))
                for model in m.values():
                    self.assertEqual(len(model['folds']),3)
                    self.assertGreaterEqual(model['rmse'],model['mae'])
            self.assertEqual(sum(r['groups'][k]['n'] for k in ['Men','Women']),2249)
            for name,c in r['contrasts'].items():
                a,b=name.split('-')
                def mae(k):
                    panel=r['stats'][k]
                    return panel['models'][panel['selected']]['mae']
                self.assertAlmostEqual(mae(a)-mae(b),c['sample'][0])
    def test_artifact(self):
        html=Path('../docs/index.html').read_text()
        self.assertNotIn('/*DATA*/',html)
        self.assertNotIn('SEQN',html)
        self.assertNotIn('<script src',html)
