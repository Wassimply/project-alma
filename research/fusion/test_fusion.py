"""No network or API calls. Run with the acquisition cache available."""
import unittest
import json
import numpy as np
from scipy.spatial.distance import cdist
from features import cohort, prepared, blocks, matrices, CACHE
from signals import spectrum, F, OUT
from packet import packet
from evaluate import read_response, metric, MODES, ranking


class FusionTest(unittest.TestCase):
    def test_known_tone(self):
        rng = np.random.default_rng(42)
        noise = rng.normal(size=(128*300,3))
        noise[:,0] += 4*np.sin(2*np.pi*5*np.arange(len(noise))/128)
        hv,n = spectrum(noise)
        self.assertAlmostEqual(F[np.argmax(hv)],5,delta=.3)
        self.assertEqual(n,13)
        with self.assertRaises(ValueError):
            spectrum(noise[:30])

    def test_ranking(self):
        y = np.array([1,1,2,3,2])
        p = {'perfect':y,'tied':y*0,'reversed':-y}
        folds = {0:([],np.arange(3)),1:([],np.arange(3,5))}
        stats = ranking(y,p,folds)
        self.assertEqual(stats['unequal_pairs'],3)
        self.assertEqual(stats['concordance'],{'perfect':1.,'tied':.5,'reversed':0.})

    def test_recording_checks(self):
        flags = json.loads((CACHE/'audit.json').read_text())
        self.assertEqual(len(flags),139)
        self.assertEqual(sum('duplicate' in v for v in flags.values()),6)
        self.assertIn('id',flags['OWHVSR28'])
        self.assertIn('gps',flags['OWHVSR44'])
        self.assertEqual(len(prepared()),136)
        self.assertEqual(len(cohort()),20)
        self.assertEqual(set(cohort().index)&{k for k in flags if flags[k]},set())

    def test_spatial_integrity(self):
        for r in (100,250,500):
            d = cohort(r)
            self.assertTrue(d.dec_well_number.is_unique)
            self.assertTrue(d.distance.le(r).all())
            self.assertTrue(d.valid.all())
            self.assertTrue(np.isfinite(d.gpm).all())
            self.assertTrue(all(np.isfinite(a).all() for a in matrices(d).values()))
        d = cohort()
        p = d[['x','y','wx','wy']].to_numpy()
        cases = []
        for a,b in blocks(d).values():
            self.assertGreater(cdist(p[a].reshape(-1,2),p[b].reshape(-1,2)).min(),1000)
            cases.extend(b)
        self.assertEqual(sorted(cases),list(range(len(d))))

    def test_blinding(self):
        d = cohort()
        for a,b in blocks(d).values():
            altered = d.copy()
            altered.loc[d.index[b],'gpm'] = 1234567
            for mode in MODES:
                img,data,idx = packet(d,a,b,mode)
                img2,data2,idx2 = packet(altered,a,b,mode)
                self.assertEqual(img.tobytes(),img2.tobytes())
                self.assertEqual(data,data2)
                self.assertEqual(idx,idx2)
                for row in data['rows']:
                    self.assertEqual('gpm' in row,row['id'].startswith('T'))
                    self.assertEqual('unit' in row,mode in ('fusion','satellite_geology'))
                    self.assertEqual('hv' in row,mode in ('fusion','vibration'))
                    self.assertEqual('reflectance' in row,mode!='vibration')
                    self.assertFalse(set(row)&{'x','y','wx','wy','dec_well_number'})
            _,orig,_ = packet(d,a,b)
            for i in range(1,4):
                _,dummy,_ = packet(d,a,b,shift=i)
                for one,two in zip(orig['rows'],dummy['rows']):
                    if 'gpm' in one:
                        self.assertEqual(one,two)
                    else:
                        self.assertEqual(one['reflectance'],two['reflectance'])
                        self.assertNotEqual(one['hv'],two['hv'])

    def test_frozen_model_results(self):
        responses = [read_response(f.stem) for f in OUT.glob('*.json') if f.stem!='summary']
        self.assertEqual(len(responses),23)
        self.assertEqual(sum(len(r['predictions']) for r in responses if r['fold'] in ('middle','south')),13)
        for r in responses:
            inputs = json.loads((CACHE/(r['fold']+'.json')).read_text())
            self.assertEqual(set(r['predictions']),{x['id'] for x in inputs['rows'] if 'gpm' not in x})
        with self.assertRaises(ValueError):
            metric([1,2],[-1,2])


if __name__=='__main__':
    unittest.main()
