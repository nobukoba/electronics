"""Additional Rev A constraints, executed by check.py after file comparison."""
from collections import Counter
import math, csv
def check_fpga(b, pcb, k):
    u=b.FindFootprintByReference('U1')
    assert u.GetValue()=='XC7S15-2FTGB196C'
    balls={r['pad']:r['function'] for r in csv.DictReader(open('design/balls.csv'))}
    assert len(balls)==len(list(u.Pads()))==196
    rails=dict(VCCINT='1V0',VCCBRAM='1V0',VCCAUX='1V8',GND='GND',
               VCCO_0='2V5',VCCO_14='2V5',VCCO_34='2V5',CFGBVS_0='2V5',
               M0_0='2V5',M1_0='GND',M2_0='GND',DXP_0='GND',DXN_0='GND')
    assert rails.keys()<=set(balls.values())
    for p,f in balls.items():
        if f in rails:assert pcb['U1',p]==rails[f],(p,f)
    assert b.GetCopperLayerCount()==6
    assert {z.GetLayer() for z in b.Zones() if z.GetNetname().strip('/')=='GND'}=={k.In1_Cu,k.In2_Cu,k.In4_Cu}
    vias=[v for v in b.GetTracks() if isinstance(v,k.PCB_VIA)]
    gap=min(math.hypot(p.GetPosition().x-v.GetPosition().x,p.GetPosition().y-v.GetPosition().y)
            -(p.GetSize().x+v.GetWidth(k.F_Cu))/2 for p in u.Pads() for v in vias)/1e6
    assert gap>=.1,gap
    counts=Counter()
    for i in [*range(14,40),*range(59,71)]:
        r='C'+str(i)
        assert pcb[r,'2']=='GND'
        counts[pcb[r,'1'],b.FindFootprintByReference(r).GetValue()]+=1
    for n,req in [('1V0',(1,1,3,3)),('1V8',(0,1,1,2)),('2V5',(0,1,6,12))]:
        for v,q in zip(('100u','47u','4u7','470n'),req):
            assert counts[n,v]>=q,(n,v,q)
    print('PASS U1 rails, mode, reference layers, nominal capacitor counts. Min BGA land to via land %.3f mm'%gap)


