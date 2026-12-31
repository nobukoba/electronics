"""Validate exported tables and tabulate finite-record sensitivity from raw solver output."""
from pathlib import Path
import re,csv
import numpy as np
from measure import traces,db,spec,zones

def rows(file):
    with open(file+'.csv') as fp:
        return list(csv.DictReader(fp))

def limits(data,*fields):
    for k in fields:
        values=[float(r[k]) for r in data]
        assert np.isfinite(values).all()
        print(k,min(values),max(values))

def history(data):
    with open('convergence.csv','w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('run cells iterations seconds unused_boxes sampled_steps sampled_dB fraction record_ns local_MHz adjacent_at_local_dB adjacent_at_1GHz_dB'.split())
        for r in data:
            n=r['run']
            raw=Path(n+'.log').read_text(encoding='utf-8-sig')
            it,cells,seconds=re.search(r'Time for (\d+) iterations with ([\d.]+) cells\s*:\s*([\d.]+) sec',raw).groups()
            steps=re.findall(r'Timestep:\s*(\d+).*\(\s*(-?\s*[\d.]+)dB\)',raw)
            j=int(re.search(r'\d+',n)[0])-1
            u,i=traces(n)
            for part in [.25,.5,.75,1.]:
                ts,energy=min(steps,key=lambda a:abs(int(a[0])-int(it)*part))
                S=spec(u,i,np.array([float(r['local_MHz'])*1e6,1e9]),j,part)
                a=db(abs(S[zones(j)['adjacent']]).max(axis=0))
                if part==1:assert abs(a[0]-float(r['local_dB']))<.001
                w.writerow([n,int(float(cells)),it,seconds,raw.count('Unused primitive'),ts,energy.replace(' ',''),part,
                            round(u[0,int(part*u.shape[1])-1,0]*1e9,4),r['local_MHz'],*np.round(a,5)])

if __name__=='__main__':
    import sys
    data=rows('audit')
    full=[r for r in data if r['run'].startswith('full')]
    assert len(rows('conductors'))==16 and all(r['connected']=='True' for r in rows('conductors'))
    if '--raw' in sys.argv:history(data)
    assert len(full)==16 and len(data)==19 and len(rows('convergence'))==76
    print('energy stop',sum(int(r['residual_pass']) for r in data),'/19')
    print('adjacent passes at 5GHz',sum(float(r['local_dB'])<=-40 for r in full),'/16')
    limits(full,'adj1_dB','adj3_dB','local_dB','delta75_local_dB','delta75_1GHz_dB','delta75_uV','adj_pulse_uV',
           'max_sum_sq','refl1_dB','minThru1_dB','minThru5_dB','opposite1_dB','opposite5_dB')
    limits(rows('quality'),'sigma_max','max_abs_reciprocity_error')
    limits(rows('simultaneous'),'synchronous_uV','absolute_sum_uV')
    a=[r for r in rows('linked') if r['role']=='active']
    q=[r for r in rows('linked') if r['role']=='quiet']
    assert len(a)==216 and len(q)==108 and len(rows('linked'))==324
    assert len(set(tuple(list(r.values())[:6]) for r in a+q))==324
    limits(a,'condition','lead_ns','tail_ns','rxMin','hits200','hits400','hits600','lpMax','lpMin','width400_ns')
    limits(q,'quiet_lp_uV','quiet_rx_uV')
    print('active threshold failures',sum(any(int(float(r[k]))!=2 for k in ['hits200','hits400','hits600']) for r in a))
    print('active edge failures',sum(any(not 0<float(r[k])<1 for k in ['lead_ns','tail_ns']) for r in a))
    for hz in [100,10000,100000,1000000]:
        print(hz,'Hz')
        limits([r for r in rows('ripple') if r['stimulus']=='port' and int(r['Hz'])==hz],'VCMP_mVpp','VAMP_mVpp','VREF_mVpp')
