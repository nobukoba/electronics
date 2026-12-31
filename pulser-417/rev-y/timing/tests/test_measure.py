import csv,unittest,tempfile
from thresholds import events,np
from measure import analyse,Path
class Check(unittest.TestCase):
    def test_hysteresis(self):
        t=np.arange(7.)
        y=np.array([0.,-20,-9,-12,-7,-20,0])
        self.assertEqual(len(events(t,y,10)),3)
        self.assertEqual(len(events(t,y,10,2)),2)
        self.assertAlmostEqual(events(t,y,10)[0][0],.5)
    def test_not_reset(self):
        with self.assertRaises(ValueError):events(np.arange(3.),np.array([0,-10,-4]),5,2)
    def test_scope(self):
        path=Path(__file__).parent/'wave-1m-2p.csv'
        t,y=np.loadtxt(path,delimiter=',',skiprows=1).T
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'scope.csv'
            np.savetxt(p,np.c_[t*1e-9,(y+2.2)/1000],delimiter=',',header='seconds,V')
            r=list(analyse(p))[1]
            self.assertAlmostEqual(r[5],-793.82,delta=.05)
            self.assertEqual(r[10:13],[-10,0,1])
            self.assertAlmostEqual(r[13],12.65,delta=.02)
            self.assertAlmostEqual(r[14],3.23,delta=.02)
    def test_saved(self):
        root=Path(__file__).parent
        with (root/'grid.csv').open() as f:table=list(csv.DictReader(f))
        for x in table:
            p=root/f"wave-{x['length_m']}m-{x['input_pF']}p.csv"
            if x['term_ohm']!='50' or not p.exists():continue
            a=list(analyse(p,unit='nsmV'))
            self.assertAlmostEqual(a[0][5],float(x['peak_mV']),delta=.1)
            self.assertAlmostEqual(a[0][6],float(x['width_ns']),delta=.003)
if __name__=='__main__':unittest.main()
