"""Run under the same environment as stable.py."""
import unittest
from stable import np,measure,events
from stable_noise import crossing,bandlimited

class StableTests(unittest.TestCase):
    def test_trigger_and_reset(self):
        t=np.arange(11.,21.)
        v=np.array([0.,-20.,-800.,-20.,0.,-9.,-11.,-8.,0.,0.])
        row=measure(t,v)
        self.assertEqual(row[0],.5)
        self.assertEqual(row[2],3.)
        self.assertAlmostEqual(row[5],100.)
        self.assertEqual(row[6],-11.)
        self.assertEqual(row[7+5],1)
        np.testing.assert_allclose(crossing(t,v,10,0,11.5),[0,0,1,0])
    def test_hysteresis_reset(self):
        t=np.arange(7.)
        y=np.array([0,-12,-9,-12,-11,-9,0])
        for hyst in [0,2]:
            ref=events(t,y,10,hyst)
            self.assertEqual(len(ref),2 if not hyst else 1)
            self.assertEqual(crossing(t,y,10,hyst,ref[0][0])[2],not hyst)
    def test_noise(self):
        x=bandlimited(7,256,8192,.01,.5)
        self.assertLess(abs(x.std()-1.),.03)
        self.assertLess(abs(np.fft.rfft(x,axis=1)[:,41:]).max(),1e-8)
    def test_early_hit(self):
        t=np.arange(6.)
        y=np.array([0,-20,0,-20,-800,0])
        np.testing.assert_allclose(crossing(t,y,10,0,2.5),[0,1,1,0])
if __name__=='__main__':unittest.main()
