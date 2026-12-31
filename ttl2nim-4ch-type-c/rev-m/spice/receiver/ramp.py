"""Four linked channels. Run from rev-m/spice/receiver."""
import analysis as a, csv, numpy as np, itertools
from tolerance import cable
cable=cable.split('Oprop')[0]+'Tprop a4 0 right 0 Z0=50 TD=5.05274n\n.ends coax'
def circuit(sections,rsource,first,L,noise):
 t=a.net(full=True,rs=rsource,edge=1.25)
 for part in (a.cmp,a.opa,'Vin src 0 pulse(0 3.3 2n 1.25n 1.25n 20n 100n)','Vref ref 0 1.6133333333333333','Vp vp 0 4.84','Vm vm 0 -4.45','.model coax LTRA(R=0 L=250n C=100p G=0 LEN=1 LININTERP)','.options reltol=0.0005'):
  assert t.count(part)==1,part[:35]
  t=t.replace(part,'')
 t=t.replace('Oin a 0 b 0 coax','Xinput a b coax').replace('Oline tx 0 rx 0 coax','Xoutput tx rx coax').replace('ref vp 0 q','ref vc 0 q')
 # Nominal drive voltages; imposed converter ripple, not a switching model.
 quiet=t.replace(' a b coax',' a b segmented').replace(' tx rx coax',' tx rx segmented')
 line=cable.split('Tprop')[0].replace('subckt coax','subckt segmented')
 prev='a4'
 for i in range(sections):
  out='right' if i==sections-1 else f's{i}'
  line+=f'Cfront{i} {prev} 0 {101.0548/(2*sections)}p\nLline{i} {prev} {out} {252.637/sections}n\nCend{i} {out} 0 {101.0548/(2*sections)}p\n'
  prev=out
 line+='.ends segmented'

 net=f"""Vbat bus 0 5
R5 bus usb .5
C1 usb 0 4.7u
Vinv raw 0 sin(-4.65 {noise} 2Meg)
C3 raw 0 10u
R6 usb comp 1
R7 usb amp 1
R8 raw neg 1
C5 comp 0 1u
C6 amp 0 1u
C7 neg 0 4.7u
R3 comp vref 20k
R4 vref 0 10k
C4 vref 0 100n
.options reltol=.0005 method=gear maxord=2
{a.cmp}
{a.opa}
{cable}
{line}
.subckt channel src rx vc vp vm ref
{t}
.ends channel
.subckt quiet src rx vc vp vm ref
{quiet}
.ends quiet
"""
 for j in range(1,5):
  drive='pulse(0 3.3 42n 1.25n 1.25n 20n 100n)' if j!=1 or first=='pulse' else (f'pwl(0 0 0.1n 0 4n {first})' if first else '0')
  kind='quiet' if j==1 and first!='pulse' else 'channel'
  net+=f'Vsig{j} s{j} 0 {drive}\nXch{j} s{j} rx{j} vc{j} vp{j} vm{j} ref{j} {kind}\n'
  for node,rail in [('vc','comp'),('vp','amp'),('vm','neg'),('ref','vref')]:
   k=node+str(j)
   net+=f'R{k} {rail} w{k} .035\nL{k} w{k} {k} {L}n\nRd{k} {k} c{k} .035\nLd{k} c{k} d{k} .6n\nC{k} d{k} 0 100n\n'
 return net+'\n.save v(rx1) v(rx2) v(rx3) v(rx4) v(ref1) v(vc1) v(vp1) v(vm1)\n'
def test(sections,rs,first,L,noise,step):
 data=a.run(circuit(sections,rs,first,L,noise),f'tran {step}p 110n 0 {step}p','time rx1 rx2 rx3 rx4 ref1 vc1 vp1 vm1')
 t=data[0]*1e9
 assert t[-1]>109.99 and all(np.isfinite(z).all() for z in data)
 data=[z[t>42] for z in data];t=data[0]*1e9-40
 def crossings(z):return np.count_nonzero(np.diff(z<-.4))
 return [rs,first,L,noise,step,*map(crossings,data[1:5]),*np.round([np.ptp(z)*1e3 for z in [data[1],*data[5:]]],5),data[2][(t>30)&(t<32)].mean(),data[5][0]]
