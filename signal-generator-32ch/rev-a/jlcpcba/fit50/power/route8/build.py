import sys,json,csv,pcbnew as k
from pathlib import Path
sys.path.insert(0,'../filter')
from reroute import xy,pos
b=k.LoadBoard('../route7/sg32.kicad_pcb')
old,new,shift=json.load(open('changes.json'))
for ref,(dx,dy) in shift.items():
 f=b.FindFootprintByReference(ref)
 f.Move(k.VECTOR2I(round(dx*1e6),round(dy*1e6)))
for g in b.GetDrawings():
 if isinstance(g,k.PCB_TEXT) and g.GetText()=='GND':g.Move(k.VECTOR2I(65000,0))
removed=[]
for t in list(b.GetTracks()):
 if isinstance(t,k.PCB_VIA):continue
 row=[t.GetNetname(),b.GetLayerName(t.GetLayer()),list(xy(t.GetStart())),list(xy(t.GetEnd())),round(t.GetWidth()/1e6,6)]
 if row in old:
  b.Delete(t);removed.append(row)
assert sorted(removed)==sorted(old)
for n,l,a,c,w in new:
 t=k.PCB_TRACK(b);t.SetNet(b.FindNet(n));t.SetLayer(b.GetLayerID(l))
 t.SetStart(pos(a));t.SetEnd(pos(c));t.SetWidth(round(w*1e6))
 d=t.GetEnd()-t.GetStart()
 assert (not d.x or not d.y or abs(d.x)==abs(d.y)) and (d.x or d.y),(a,c)
 b.Add(t)
k.SaveBoard('sg32.kicad_pcb',b)
with open('../route7/CPL-FIT50.csv') as f,open('CPL-FIT50.csv','w',newline='') as g:
 w=csv.writer(g)
 for r in csv.reader(f):
  if r[0] in shift:
   x,y=shift[r[0]]
   r[1:3]=[round(float(r[1])+x,6),round(float(r[2])-y,6)]
  w.writerow(r)
g=json.load(open('../route4/geometry.json'))
lv=lambda row:row[0].startswith('/CH')
for n,l,a,c,w in filter(lv,old):
 u,v,=[(u,v) for m,h,u,v,d in new if n==m and h==l and w==d and max(abs(i-j) for i,j in zip(a+c,u+v))<.065][0]
 for p in g[n]:
  if p[2]==0 and p[:2] in (a,c):p[:2]=u if p[:2]==a else v
json.dump(g,open('geometry.json','w'),indent=1)
