"""Offline checks for packet integrity, fold separation and scoring."""
import unittest
from build import C,OUT,np,json,cohort,blocks,wavfile,match
from score import compare

class TestStudy(unittest.TestCase):
    def test_ranking(self):
        y=np.array([1,1,2])
        for p,want in [(y,1),(-y,0),(y*0,.5)]:
            m=compare([(y,p)])
            self.assertEqual(m['pairs'],2)
            self.assertEqual(m['concordance'],want)

    def test_packets(self):
        d=cohort()
        groups=json.loads((C/'groups.json').read_text())
        for group,(t,q) in groups.items():
            self.assertFalse(set(t)&set(q))
            if group in blocks(d):
                a,b=blocks(d)[group]
                self.assertEqual(list(d.index[a]),t)
                self.assertEqual(list(d.index[b]),q)
            else:
                a=match(group).loc[q]
                self.assertTrue(a.w.is_unique and a.distance.le(250).all())
            n=len(t)+len(q)
            order=[]
            for rev in range(2):
                tag=group+str(rev)
                order.append(json.loads((C/(tag+'.order')).read_text()))
                self.assertCountEqual(order[-1],q)
                for path in C.glob(tag+'_*.json'):
                    rows=json.loads(path.read_text())
                    self.assertEqual(n,len(rows))
                    self.assertEqual(len(q),sum('gpm' not in r for r in rows))
                    for j,r in enumerate(rows):
                        self.assertEqual('gpm' in r,r['id'].startswith('T'))
                        self.assertTrue(set(r)<={'id','gpm','landsat','unit','rain','start'})
                        if 'raw' in path.stem:self.assertEqual(r['start'],j*2.25)
                waves=[]
                for i in range(3):
                    rate,x=wavfile.read(C/f'{tag}.{i}.wav')
                    self.assertEqual(rate,16000)
                    waves.append(x.reshape(n,36000))
                a=np.stack(waves,axis=-1)
                self.assertFalse(a[:,32000:].any())
                self.assertTrue((a[:,:32000].std(axis=1)>0).all())
                if rev:
                    np.testing.assert_array_equal(a,np.concatenate([first[:len(t)][::-1],first[len(t):][::-1]]))
                else:first=a
            self.assertEqual(order[0],order[1][::-1])

    def test_results(self):
        files=list(OUT.glob('*[01]_*.json'))
        self.assertEqual(len(files),34)
        for f in files:
            result=json.loads(f.read_text())
            rows=json.loads((C/f.name).read_text())
            self.assertEqual(set(result['predictions']),{r['id'] for r in rows if 'gpm' not in r})
            self.assertEqual(result['model'],'gpt-6.3-astra')
if __name__=='__main__':unittest.main()
