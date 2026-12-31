from y3_power import *
from y3 import net
d=dst.parent/'Y4'
def startup(args):
    v,esr,variant,*rest=args
    temp=rest[0] if rest else 25
    deck=net((*std[:7],15,*std[8:]),1,block=(dst/'0.2.inc').read_text())
    def capture(s,**kw):
        s=s.replace('reltol=.001','reltol=.003 trtol=7').replace('v(vin) i(Vcell)','v(logic) v(base)')
        if rest:s=s.replace('R11 rbnode base 330.0','R11 rbnode base 270').replace('2n 250u 0 2n','2n 450u 0 2n')
        if variant.startswith('r'):s=s.replace('R7 pin vp 100000','R7 pin vp '+variant[1:])
        if variant.startswith('c'):s=s.replace('R12 base vp',f'Cb base 0 {variant[1:]}p\nR12 base vp')
        if variant.startswith('b'):s=s.replace('R12 base vp 3900','R12 base vp '+variant[1:])
        if variant=='pull':s=s.replace('R12 base vp 3900','R12 base 0 3900')
        if variant=='delay':s=s.replace('C6 en 0 100n','C6 en 0 470n')
        if variant=='off':s=s.replace('Vg logic bond 0','Vg 0 bond 0')
        if variant=='bleed':s=s.replace('R7 pin vp 100000','R7 pin vp 10000')
        if rest:assert "R11 rbnode base 270" in s and "450u" in s
        t,r,y,c,g,b=simulate(s,**kw)
        i=y.argmin()
        return [*args,t[i]*1e6,min(y)*1e3,r[i],c[i],g[i],b[i],max(g),max(b),sum((y[1:]<-.01)&(y[:-1]>=-.01))]
    src=Path(__file__).with_name('y3_power.py').read_text()
    ns=dict(globals(),circuit=lambda *a:deck,capture=capture,rest=rest)
    exec('def power('+src.split('def power(')[1].split('    t,rail,y,clk,vin,current=simulate')[0]+'    return capture(s,stop=.00045 if rest else .00025)',ns)
    return ns['power']((v,esr,temp,10,'rise'))
if __name__=='__main__':
    import sys
    if '--margin' in sys.argv:
        jobs=[(v,r,c,t) for v,r in [(3.2,10),(3,15),(2.8,25)] for c in ('c11.4','c9.5') for t in [0]]+[(3.2,10,'c12',t) for t in [0,25,70]]
        with ThreadPoolExecutor(9) as pool,(d/'margin-start.csv').open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow('cell ESR test temp us min_mV rail clk logic base max_logic max_base hits'.split())
            for row in pool.map(startup,jobs):w.writerow(row);f.flush()
        sys.exit()
    if '--candidate' in sys.argv:
        with ThreadPoolExecutor(9) as pool,(d/'candidate-start.csv').open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow('cell ESR test temp us min_mV rail clk logic base max_logic max_base hits'.split())
            for row in pool.map(startup,[(v,r,'c10',t) for v,r in [(3.2,10),(3,15),(2.8,25)] for t in (25,0,70)]):w.writerow(row);f.flush()
        sys.exit()
    test='--passive' in sys.argv
    with ThreadPoolExecutor(12) as pool,(d/('passive.csv' if test else 'start.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('cell ESR test us min_mV rail clk logic base max_logic max_base hits'.split())
        for row in pool.map(startup,[(v,r,k) for v,r in ([(3.2,10)] if test else [(3.2,10),(3,15)]) for k in (['r4700','r2200','r1000','r470','c1','c2.2','c4.7','c10','c22','b2200','b1500','b10000'] if test else ['std','pull','delay','off','bleed'])]):w.writerow(row);f.flush()
