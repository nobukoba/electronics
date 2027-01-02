"""Apply saved candidate routes, without changing stack-up, components or DRC rules."""
import sys,math,json
from pathlib import Path
import pcbnew as k
sys.path.insert(0,'../filter')
from reroute import pos
import re
base=Path('../dfm1/sg32.kicad_pcb').read_text(encoding='utf8')
def transform(m):
 def move(q):
  x,y=map(float,q.groups())
  return f'(xy {126.9+(x-137.5)*.85:.6f} {81.65+(y-74.25)*.85:.6f})'
 return re.sub(r'\(xy ([\d.]+) ([\d.]+)\)',move,m[0])
base,count=re.subn(r'(?ms)^\t\(gr_poly\s.*?^\t\)$',transform,base)
assert count==5
corners=[(20.955,-5.21),(20.255,-6.16),(21.655,-6.16)]
mark=''.join(f'(fp_line (start {x} {y})(end {a} {c})(stroke(width 0.20)(type solid))(layer "F.SilkS"))' for (x,y),(a,c) in zip(corners,corners[1:]+corners[:1]))
def label(s):
 s,count=re.subn(r'\(fp_line\s+\(start 20 -5\.2\)\s*\(end 22 -5\.2\).*?\(layer "F.SilkS"\)\s*(?:\(uuid "[^"]+"\)\s*)?\)',mark,s,flags=re.S)
 assert count==1
 return s
base=label(base)
for text,y in [('5V DC',61.25),('CTR +',62.75)]:
 base=base.rstrip()[:-1]+f'\n(gr_text "{text}" (at 120.6 {y} 0)(layer "F.SilkS")(effects(font(size 0.93 0.83)(thickness 0.155))))\n)\n'

Path('sg32.kicad_pcb').write_text(base,encoding='utf8')
b=k.LoadBoard('sg32.kicad_pcb')
for g in b.GetDrawings():
 if isinstance(g,k.PCB_TEXT):
  if g.GetText()=='Jan. 2, 2027':g.SetPosition(pos((45,47.85)))
  if g.GetText()=='By NK & Codex':g.SetPosition(pos((29,47.85)))
for t in list(b.GetTracks()):
 if isinstance(t,k.PCB_VIA):
  if t.GetPosition()==pos((29.5,10.6266)):t.SetPosition(pos((29.1,10.6)))
 elif t.GetEnd()==pos((29.5,10.6266)):
  t.SetEnd(pos((29.5,10.2)))
  q=t.Duplicate();q.SetStart(t.GetEnd());q.SetEnd(pos((29.1,10.6)));b.Add(q)
layers=['F.Cu','In3.Cu','B.Cu']
jobs=json.loads(Path('jobs.json').read_text())
paths=Path('paths.txt').read_text().splitlines()
assert len(jobs)==len(paths)
geom={}
narrow=set(map(tuple,json.loads(Path('narrow.json').read_text())))
for i,((n,w,A,B),row) in enumerate(zip(jobs,paths)):
 flag,*p=map(int,row.split())
 if not p:continue
 def decode(q):return [(q%751)/10,(q//751%501)/10,q//(751*501)]
 if decode(p[0])[:2]!=[x/10 for x in A[:2]]:p.reverse()
 assert decode(p[0])[:2]==[x/10 for x in A[:2]] and decode(p[-1])[:2]==[x/10 for x in B[:2]]
 idx=[j for j,q in enumerate(p) if not j or j==len(p)-1 or ((i,j) in narrow)!=((i,j-1) in narrow) or p[j-1]+p[j+1]!=2*q]
 pts=[decode(p[j]) for j in idx]
 # Remove duplicates along power trunks, terminate at pads/vias and remove a folded end inside R33.
 if i==38:pts[:2]=[[26.4,31.6,0],[25.4,32.6,0]]
 if i==36:pts=pts[1:]
 if i in (38,41,46,111,228):pts=pts[:-1]

 if i==111:pts.append([52.25,35.4,0])
 if i==229:pts[0]=[56.5,6.2,0]
 if i==84:pts=[[12.2,31.56,1],[11.56,32.2,1]]+pts[1:]
 if i==85:pts[0]=[22.02,31.28,1]
 if i==102:pts[-2:]=[[18.05,20.95,1],[17.85,20.95,1]]
 if i==83:pts[-1]=[10.1,30.31,0]
 if i==47:pts[0:1]=[[43.575,28,2],[43.6,28,2]]
 if i==105:pts[-1]=[43.575,22.025,2];pts.append([43.575,22,2])
 if i==107:pts[-1]=[43.6,22,0];pts.append([43.575,22,0])
 if i==104:pts[-1]=[41.41254,22.38746,1];pts.append([41.41254,22.44009,1])
 if i==89:pts[-1]=[59.3,35.09737,0];pts.append([59.28746,35.10991,0])
 if i==93:pts[-1]=[59.30991,35.99009,0];pts.append([59.28746,35.99009,0])
 if i==99:pts[-1]=[4.6,18.97,0];pts.append([4.60541,18.96459,0])
 if n.startswith('/CH'):
  result=[];ix=[]
  for j,p in enumerate(pts):
   if j and j+1<len(pts) and pts[j-1][2]==p[2]==pts[j+1][2]:
    a,c=pts[j-1],pts[j+1]
    if abs(sum((a[u]-p[u])*(c[u]-p[u]) for u in (0,1)))<1e-9:
     for q in (a,c):
      length=max(abs(q[u]-p[u]) for u in (0,1))
      result.append([round(p[u]+(q[u]-p[u])*.037/length,6) for u in (0,1)]+[p[2]])
     ix.extend([idx[j-1] if (i,idx[j-1]) in narrow else idx[j],idx[j]])
     continue
   result.append(p);ix.append(idx[j])
  pts,idx=result,ix
 net=b.FindNet(n)
 for r,((x,y,z),(X,Y,Z)) in enumerate(zip(pts,pts[1:])):
  w=.10 if r<len(idx) and (i,idx[r]) in narrow else jobs[i][1]
  if i==47 and r:w=.10 if (i,idx[r-1]) in narrow else jobs[i][1]
  if i in (36,38,41,83,84,85,89,93,99,102,104,105,107,111,228):w=jobs[i][1]
  if i in (88,90) and r==0:continue
  if i==63 and (x,y)==(64.4,26.4) and (X,Y)==(64.2,26.4):continue
  if Z==z:
   t=k.PCB_TRACK(b);t.SetStart(pos((x,y)));t.SetEnd(pos((X,Y)));t.SetWidth(round(w*1e6));t.SetLayer(b.GetLayerID(layers[z]))
  else:
   assert x==X and y==Y,(i,pts)
   t=k.PCB_VIA(b);t.SetPosition(pos((x,y)));t.SetWidth(510000);t.SetDrill(300000);t.SetLayerPair(k.F_Cu,k.B_Cu)
  t.SetNet(net);b.Add(t)
 if n.startswith('/CH'):geom[n]=pts
Path('geometry.json').write_text(json.dumps(geom,indent=1))
k.SaveBoard('sg32.kicad_pcb',b)
