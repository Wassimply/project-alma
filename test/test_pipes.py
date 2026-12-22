"""Offline cross-checks of the pipe experiments and controls."""
import csv
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from evals.pipes import benchmark as b
from evals.pipes import shift


class PipeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = b.load()
        cls.report = b.report()

    def test_provenance_and_sampling_grid(self):
        with b.TABLE.open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 280)
        self.assertEqual(len({r['sha256'] for r in rows}), 280)
        self.assertEqual(sum(r['rate']=='25600' for r in rows), 160)
        self.assertEqual(sum(r['noise']=='NN' for r in rows), 40)
        for r in rows:
            tokens = [r['layout'], r['state'], r['flow']]
            if r['noise'] != '-':
                tokens.append(r['noise'])
            self.assertEqual(Path(r['source']).stem, '_'.join(tokens+[r['sensor']]))
        self.assertEqual(len(self.data), 40)

    def test_reject_missing_duplicate_and_nonfinite(self):
        src = b.TABLE.read_text().splitlines()
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'bad.csv'
            for lines in [src[:-1], src+[src[1]], src[:1]+[src[1].rsplit(',',1)[0]+',nan']+src[2:]]:
                path.write_text('\n'.join(lines))
                with self.assertRaises(ValueError):
                    b.load(path)

    def test_no_train_test_overlap(self):
        for split, n, train_n in [('layout',2,20),('demand',4,30),('both',8,15)]:
            covered = []
            folds = list(b.folds(list(self.data), split))
            self.assertEqual(len(folds), n)
            for _, train, test in folds:
                self.assertEqual(len(train), train_n)
                self.assertFalse(set(train) & set(test))
                for i, axis in enumerate(('layout','demand')):
                    if split in (axis,'both'):
                        self.assertFalse({k[i] for k in train} & {k[i] for k in test})
                covered.extend(test)
            self.assertCountEqual(covered, self.data.keys())

    def test_layout_moves_the_spectra_more_than_most_leaks(self):
        stored = json.loads(shift.OUTPUT.read_text())
        self.assertEqual(shift.report(), stored)
        # Recompute one leak and one layout distance without the shared helpers.
        with b.TABLE.open() as f:
            rows = [r for r in csv.DictReader(f) if r['noise'] != 'NN' and r['flow'] == 'ND']
        bands = [k for k in rows[0] if k.startswith('db_')]
        def vector(layout, state):
            chosen = sorted((r for r in rows if r['layout'] == layout and r['state'] == state), key=lambda r: r['sensor'])
            return [float(r[k]) for r in chosen for k in bands]
        def rms(x, y):
            return math.sqrt(sum((p-q)**2 for p, q in zip(x, y))/len(x))
        self.assertEqual(len(vector('BR', 'NL')), 54)
        self.assertAlmostEqual(rms(vector('BR', 'NL'), vector('LO', 'NL')),
                               shift.distance(self.data, ('BR', 'ND', 'NL'), ('LO', 'ND', 'NL')))
        self.assertAlmostEqual(rms(vector('BR', 'NL'), vector('BR', 'OL')),
                               shift.distance(self.data, ('BR', 'ND', 'NL'), ('BR', 'ND', 'OL')))
        self.assertEqual([stored[k]['layout_exceeds_leak'] for k in ('all', 'hydrophone', 'accelerometer', 'pressure')],
                         [29, 32, 18, 31])

    def test_predictions_from_independent_neighbours(self):
        for split, hits, fp in [('layout',32,7),('demand',32,1),('both',31,8)]:
            m = self.report['splits'][split]['nearest']
            self.assertEqual((m['detected'], m['false_alarms']), (hits,fp))
            self.assertEqual(m['balanced_accuracy'], (hits/32+1-fp/8)/2)
            for r in m['predictions']:
                def vector(k):
                    return [x for s in b.SENSORS for x in self.data[k][s]]
                query = (r['layout'],r['flow'],r['state'])
                permitted = [k for k in self.data
                             if (split=='layout' or k[1]!=query[1])
                             and (split=='demand' or k[0]!=query[0])]
                neighbour = min(permitted,key=lambda k:math.dist(vector(query),vector(k)))
                self.assertEqual(r['alarm'], neighbour[2]!='NL')
                if split=='demand':
                    self.assertEqual(neighbour[0],query[0])

    def test_calibration_excludes_target_and_quiet_files(self):
        # Perturbing test leaks cannot affect any intact-reference radius.
        original = self.report['local']['H']['predictions']
        changed = {k:{s:tuple(x+56 for x in v) for s,v in samples.items()}
                   if k[2]!='NL' else samples for k,samples in self.data.items()}
        rebuilt = b.local_reference(changed,'H')['predictions']
        self.assertEqual([r['radius'] for r in original],[r['radius'] for r in rebuilt])
        for r in self.report['calibration']['vote']['predictions']:
            self.assertEqual(set(r['reference_votes']),set(b.FLOWS)-{r['flow']})
        noisy, quiet = (self.report['noise'][s]['predictions'] for s in ('noisy','quiet'))
        self.assertEqual(len(noisy),20)
        self.assertTrue(any(a['margin'] != b_['margin'] for a,b_ in zip(noisy,quiet)))
        self.assertTrue(all(a['alarm'] == b_['alarm'] for a,b_ in zip(noisy,quiet)))
        for samples in self.data.values():
            self.assertEqual(b.features(samples,'all'),b.features({s:samples[s] for s in b.SENSORS},'all'))

    def test_saved_and_recomputed(self):
        self.assertEqual(json.loads((b.RESULTS/'scores.json').read_text()),self.report)
        self.assertEqual(self.report['calibration']['shift']['missed'],27)
        self.assertEqual(self.report['local']['H']['detected'],19)
        self.assertEqual(self.report['splits']['layout']['always']['balanced_accuracy'],.5)
