from edges import signal,d,np
a,b=[signal(5,.2,.25,.014,.0049,1,20,2,case,5,True) for case in ['MGQ','MGR']]
t,y=a
times=t[np.flatnonzero(np.diff((y<-.4).astype(int)))]
assert len(times)==2
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 410" font-family="Arial,sans-serif" fill="#152f47"><rect width="960" height="410" fill="white"/>']
def txt(x,y,word,size=14,attr=''):
 s.append(f'<text x="{x}" y="{y}" font-size="{size}" {attr}>{word}</text>')
def line(x,y,u,v,style='stroke="#d8e1e8"'):
 s.append(f'<path d="M{x},{y} L{u},{v}" {style}/>')
txt(32,36,'NIM  /  50 Ω receiver',24,'font-weight="bold"')
txt(32,60,'5 V supply   ·   3.3 V input   ·   20 ns plateau   ·   1 m cables   ·   2 pF load',15)
styles=['stroke="#067568" stroke-width="5"','stroke="#c53c16" stroke-width="2.8" stroke-dasharray="7 5"']
for i,name in enumerate(['MGQ','MGR + TVS']):
 x=658+113*i
 line(x,33,x+40,33,styles[i]);txt(x+48,38,name)
for k,origin in enumerate(times):
 x=78+465*k
 txt(x,101,['Leading edge','Trailing edge'][k],18,'font-weight="bold"')
 for tick in range(5):
  yy=132+tick*48
  line(x,yy,x+374,yy)
  txt(x-10,yy+5,str(-200*tick) if tick else '0',13,'text-anchor="end"')
 for tick in range(-2,3):
  xx=x+187+tick*93.5
  line(xx,120,xx,336)
  txt(xx,357,str(tick),13,'text-anchor="middle"')
 for (ts,volts),st in zip([a,b],styles):
  v=np.interp(origin+np.linspace(-2,2,375),ts,volts)
  pts=' '.join(f'{x+i},{132-240*u:.2f}' for i,u in enumerate(v))
  s.append(f'<polyline fill="none" {st} points="{pts}"/>')
txt(32,392,'mV  /  Time relative to each MGQ −400 mV crossing (ns)     ·     ngspice simulation',15)
(d/'waveform.svg').write_text('\n'.join(s+['</svg>']),encoding='utf8')
