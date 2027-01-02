import math,zipfile,csv
import pcbnew as k
from pathlib import Path
with zipfile.ZipFile('../M62R/M62R-KiCad.zip') as src:
 for name in src.namelist():
  p=Path('KiCad',name.replace('M62R','M62S'));p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(src.read(name).replace(b'M62R',b'M62S'))
p=Path('KiCad/M62S.kicad_pcb').resolve()
b=k.LoadBoard(str(p))
def v(x,y):return k.VECTOR2I(round((x+87.125)*1e6),round((y+46.5)*1e6))
draw=b.GetDrawings()
for d in draw:
 if d.GetLayer()==k.Edge_Cuts:width=d.GetWidth();b.Remove(d)
profile=[(-2,-2.45),(51.5,-2.45),(51.5,56.45),(-2,56.45)]
for a,c in zip(profile,profile[1:]+profile[:1]):
 s=k.PCB_SHAPE(b);s.SetShape(k.SHAPE_T_SEGMENT);s.SetLayer(k.Edge_Cuts);s.SetWidth(width);s.SetStart(v(*a));s.SetEnd(v(*c));b.Add(s)
b.GetDesignSettings().SetAuxOrigin(v(*profile[-1]))
for f in b.GetFootprints():
 if f.GetReference() not in ('H1','H2','H3','H4'):continue
 x,y=(1.45 if f.GetPosition().x<v(25,0).x else 48.05),(1.25 if f.GetPosition().y<v(0,26).y else 52.75)
 f.SetPosition(v(x,y));print(f.GetReference(),x,y)
 z=k.ZONE(b);z.SetIsRuleArea(True);z.SetLayerSet(k.LSET.AllCuMask(4));z.SetZoneName(f.GetReference()+' M2 AF4 R3')
 z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True);z.SetDoNotAllowZoneFills(True);z.SetDoNotAllowPads(True);z.SetDoNotAllowFootprints(False)
 o=z.Outline();o.NewOutline()
 for i in range(96):
  a=i*math.pi/48;t=v(x+3.002*math.cos(a),y+3.002*math.sin(a));o.Append(t.x,t.y)
 o.NewHole()
 for i in range(96):
  a=-i*math.pi/48;t=v(x+1.26*math.cos(a),y+1.26*math.sin(a));o.Append(t.x,t.y,-1,0)
 b.Add(z)
k.ZONE_FILLER(b).Fill(b.Zones());k.SaveBoard(str(p),b)
Path('M62S-BOM.csv').write_bytes(Path('../M62R/M62R-BOM.csv').read_bytes())
with open('M62S-CPL.csv','w',newline='') as g:
 w=csv.writer(g);rows=csv.reader(open('../M62R/M62R-CPL.csv'));w.writerow(next(rows))
 for r,x,y,l,t in rows:w.writerow([r,'%.4f'%(float(x)+2),'%.4f'%(float(y)+3.45),l,t])
