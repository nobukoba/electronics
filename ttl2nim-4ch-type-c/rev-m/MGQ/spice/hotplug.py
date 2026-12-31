"""MGQ supply interruption. Run with Python + NumPy and KiCad 10 ngspice."""
from pathlib import Path
import csv, sys
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'spice/receiver'))
sys.path.insert(0,str(here.parents[1]/'MGP/spice'))
from power import circuit,run

def test(rev, gap, rise, vs, rs, ls, scale, high, event, refine=1):
    q=rev!='MGP'
    # Retain previous rail models. VIN here is the switch input, after D1.
    lines,p=circuit('MGP',scale)
    if q and rev!='diode':
        lines=[x.replace('sw pump .5','sw pump 5').replace('sw usb .5','sw usb 5') for x in lines]
    end=gap+rise+100
    if event=='cold': end=rise+4500
    if event=='bounce': end=4*(gap+rise+25)+100
    # Initial DC operating point, then actively discharged port, then reapply.
    lines += [f'Vs s 0 PWL(0 {vs} 5u {vs} 5.2u 0 {gap+5.2}u 0 {gap+5.2+rise}u {vs})',
       f'Rs s w {rs}',f'Ls w port {ls}u', '.options method=gear reltol=.0005 gmin=1e-10',f'.nodeset v(neg)={vs-.98} v(raw)={vs-.88} v(sw)={vs-.3} v(vin)={vs-.29} v(pump)={vs-.6} v(cmp)={vs-.61} v(amp)={vs-.64}',
       'Cport port 0 100p','Cpin vin 0 50p','Cfly pump 0 1u',
       'Vtest vin vi 0','Vdi port dp 0',
       'D1 dp vin sch' if q else 'Rlink dp vin 1m',
       '.model sch D(Is=35u N=1.05 Rs=.035 Cjo=150p Vj=.4 M=.45)',
       'Bbody sw vi I=max(0,v(sw)-v(vi)-.55)/.08','.model body D(Is=10n N=1.2 Rs=.08)',
       f'Bc cmp 0 I={.0322 if high else .01975}*min(1,max(0,(v(cmp)-1.5)/1.5))',
       'Ba amp 0 I=.056*min(1,max(0,(v(amp)-1.5)/1.5))',
       f'Bn neg 0 I={.1337 if high else .056}*min(1,max(0,(v(neg)-1.4)/1.5))',
       'Bp pump raw I=min(.2,max(0,(v(pump)-v(raw))/2.5))*min(1,max(0,(v(pump)-2.5)/.2))',
       'R3 cmp ref 20k','R4 ref 0 10k',f'Cr ref 0 {5000 if q else 500000}p',
       'Dr ref cmp clamp','.model clamp D(Is=1n Rs=2 N=1.4)',
       f'Vext ext 0 {3.63 if high else 0}',f'Rext ext inp {(425.7 if q else 46.53)+50}',
       'Cin inp 0 3p','Din inp cmp clamp',f'Bothers ext cmp I=3*max(0,(v(ext)-v(inp))/{(425.7 if q else 46.53)+50})',
       'Rleak inp 0 1G','Roff sw 0 10k']
    if event=='bounce':
        pts='0 '+str(vs)
        for j in range(4):
            t0=5+j*(gap+rise+25)
            pts+=f' {t0}u {vs} {t0+.2}u 0 {t0+.2+gap}u 0 {t0+.2+gap+rise}u {vs}'
        lines=[x for x in lines if not x.startswith('Vs s ')]
        lines.append('Vs s 0 PWL('+pts+')')
    if rev=='MGQ':
        lines=[x.replace('0.1337*','0.145*').replace('0.0322*','0.035*') for x in lines]
    if event=='open':
        lines=[x for x in lines if not x.startswith('Vs s ')]
        lines += [f'Vs s 0 {vs}',f'Vcontact ctl 0 PWL(0 1 5u 1 5.2u 0 {gap+5.2}u 0 {gap+5.2+rise}u 1)',
                  'Bcontact cb port I=v(cb,port)*(1u+100*v(ctl))','Cc cb 0 100p']
        lines=[x.replace('Ls w port','Ls w cb') for x in lines]
    if event=='cold':
        lines=[x for x in lines if not x.startswith(('Vs s ','.nodeset'))]
        lines += [f'Vs s 0 PWL(0 0 {rise}u {vs})', 'Vgate gate 0 PWL(0 0 3810u 6)']
    if event in ('reset','cold'):
        if event=='reset': lines.append(f'Vgate gate 0 PWL(0 6 6u 6 7u 0 {gap+5.2}u 0 {gap+5.2+3810}u 6)')
        lines += [
                  'Bsw vi sw I=max(0,min(v(vi),v(gate))-v(sw))/.052',
                  'Bqd sw 0 I=v(sw)/150*min(1,max(0,1-v(vi)))']
    else:
        lines += ['Rsw vi sw .052']
    dt=(.25 if event=="cold" else min(.2,rise/8))/refine
    t,vin,sw,c,a,n,ip,iu,port,ref,pu,ec,ext,usb= run('\n'.join(lines),f'tran {dt}u {end}u 0 {dt}u',
        'time vin sw cmp amp neg vdi#branch vtest#branch port ref pump e3 vext#branch usb')

    if t[-1]<end*.999e-6:
        import ng
        print(vs,high,event,t[-1],ng.log[-3:])
    assert t[-1]>=end*.999e-6 and np.isfinite([vin,sw,c,a,n,ip,iu,ref,pu,ec,ext]).all()
    assert max(c)>3.4
    # upper bound energy per parallel resistor and per R51 over simulated record
    def energy(x,r):
        return np.sum(np.diff(t)*(x[:-1]**2+x[1:]**2)*.5/r)*1e6
    rb=10 if rev=='MGQ' else 1
    return [rev,gap,rise,vs,rs,ls,scale,high,event,refine,*[round(float(v),6) for v in
       [min(vin),max(vin),min(sw),max(sw),max(ip),min(ip),max(iu),min(iu),
        max(ref-c),max(c),max(a+n),max(pu),max(abs(ext))*250,max(abs(vin-ec))/15.035,min(port),max(port),max(vin-port),min(pu),max(abs(sw-pu)),max(abs(sw-usb)),max(abs(n)),max(abs(a)),energy(sw-pu,rb),energy(sw-usb,rb),energy(vin-ec,15.035),max(abs(iu[t>5.2e-6]))]]]


if __name__=='__main__':
    header='version gap_us rise_us V R L_uH scale high event refine vinMin vinMax swMin swMax portAmax portAmin switchAmax switchAmin refOverV cmpMax opaSpan pumpMax input_mA R51A portMin portMax D1reverse pumpMin R5V R10V negMagnitude ampMagnitude R5uJ R10uJ R51uJ switchAbsA'.split()
    cases=[]
    for rev in ['MGP','diode','MGQ']:
        cases.append((rev,500,1,5,.2,.5,1,1,'hold',1))
    for vs,rs,ls,scale in [(5,.2,.5,1),(5.25,.05,.1,1.1),(5.25,.1,2,.5),(4.75,.4,1,1.1)]:
        for high in (0,1):
            for event,gap,rise in [('cold',0,1),('cold',0,100),('open',500,1),('reset',500,1),
                                  ('hold',5,1),('hold',100,1),('hold',500,1),('hold',2000,1),
                                  ('bounce',50,1),('bounce',500,1)]:
                cases.append(('MGQ',gap,rise,vs,rs,ls,scale,high,event,1))
    for ls in [.1,2]:
        for scale in [.5,1.1]:
            cases.append(('MGQ',0,.01,5.25,.05,ls,scale,0,'cold',1))
        for event in ['cold','hold','reset']:
            cases.append(('MGQ',500,.1,5.25,.05,ls,.5,0,event,1))
    for refine in [2,4]:
        cases.append(('MGQ',2000,1,5.25,.05,.1,1.1,0,'hold',refine))
        cases.append(('MGQ',500,1,5,.2,.5,1,1,'hold',refine))
        cases.append(('MGQ',2000,1,5.25,.05,.1,1.1,1,'hold',refine))
    with (here/'hotplug.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header+['result'])
        for case in cases:
            try:
                row=test(*case)
                assert len(row)==len(header)
                out.writerow(row+['complete'])
            except Exception as err:
                out.writerow(list(case)+['']*(len(header)-len(case))+['incomplete '+repr(err)])
            f.flush()
