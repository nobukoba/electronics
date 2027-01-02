import pcbnew as k
b=k.LoadBoard('../q30/sg32.kicad_pcb')
import json,math
shift=json.load(open('shift50.json'))
g={};pads=[];kel=[]
for f in b.GetFootprints():
 n=f.GetReference();d=k.VECTOR2I(*[int(round(v*1e6)) for v in shift[n]])
 f.SetPosition(f.GetPosition()+d)
 p=k.SHAPE_POLY_SET(f.GetCourtyard(k.F_CrtYd));g[n]=p
 for pad in f.Pads():
  a=pad.GetBoundingBox();t=(a.GetX(),a.GetY(),a.GetRight(),a.GetBottom(),n)
  if n=='J1':kel.append(t)
  elif pad.GetAttribute()==k.PAD_ATTRIB_SMD:pads.append(t)
 if n.startswith(('U','J','L','Y')) or n in ['C8','C10','C12','C13','C9','C11']:print(n,round(k.ToMM(f.GetPosition().x)-100,2),round(k.ToMM(f.GetPosition().y)-60,2))
print(len(g),[(n,m) for n in g for m in g if n<m and g[n].Collide(g[m],0)])
print(min((math.hypot(max(0,a-X,x-A),max(0,b-Y,y-B))/1e6,n) for x,y,X,Y,n in pads for a,b,A,B,_ in kel))
assert len(g)==154 and not any(g[n].Collide(g[m],0) for n in g for m in g if n<m)
assert min(math.hypot(max(0,a-X,x-A),max(0,b-Y,y-B))/1e6 for x,y,X,Y,n in pads for a,b,A,B,_ in kel)>=2.03
polys={}
for n,c in g.items():
 polys[n]=[[(round(p.CPoint(i).x/1e6-100,5),round(p.CPoint(i).y/1e6-60,5)) for i in range(p.PointCount())] for p in (c.Outline(j) for j in range(c.OutlineCount()))]
json.dump(polys,open('courtyards.json','w'))
for i in range(3):
 def point(ref,net):
  return max([(p.GetPosition().x/1e6,p.GetPosition().y/1e6) for p in b.FindFootprintByReference(ref).Pads() if p.GetNetname()==net],key=lambda t:t[1])
 u='U'+str(i+4)
 sw='/SW'+str(i+1)
 print(u,'SW pad distance',round(math.dist(point(u,sw),point('L'+str(i+1),sw)),3),'VIN-Cin',round(math.dist(point(u,'/EXT5'),point('C'+str(8+2*i),'/EXT5')),3))
