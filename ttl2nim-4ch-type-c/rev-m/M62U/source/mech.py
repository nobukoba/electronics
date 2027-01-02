import FreeCAD as F,Part,json
s=Part.read("fit.step").Solids
assert len(s)==36
old,new=[json.load(open(p+'timing/layout.json')) for p in ('../M62T/','')]
f=lambda d:sorted(tuple(t) for t in d['lines'] if t[0].startswith(('IN','LP','Q','SUM','DRV','NIM')))
print('signals',len(f(new)),f(old)==f(new))
for v in old,new:print('ground vias',sum(n=='GND' and (x,y)==(u,z) for n,x,y,u,z,*_ in v['lines']))
for r,(x,y,a,_,pads) in sorted(new['parts'].items()):
 if old['parts'].get(r,[None])[:3]==[x,y,a] or r.startswith('TP'):continue
 w,d=(2.2,1.22) if a%180==0 else (1.22,2.2)
 b=Part.makeBox(w,d,1.25,F.Vector(x-2.875-w/2,52.4-y-d/2,7.1))
 print(r,[x,y,a],round(min(b.distToShape(o)[0] for o in s[:10]+s[11:]),4))
