from pathlib import Path
import pcbnew as k
p=Path('KiCad/M62R.kicad_pcb').resolve()
b=k.LoadBoard(str(p))
def v(x,y):return k.VECTOR2I(round((x+87.125)*1e6),round((y+46.5)*1e6))
def edge(a,c):
 s=k.PCB_SHAPE(b);s.SetShape(k.SHAPE_T_SEGMENT);s.SetLayer(k.Edge_Cuts);s.SetWidth(50000);s.SetStart(v(*a));s.SetEnd(v(*c));b.Add(s)
old=[a for a in b.GetDrawings() if isinstance(a,k.PCB_SHAPE) and a.GetLayer()==k.Edge_Cuts and min(a.GetStart().y,a.GetEnd().y)<46500000 and min(a.GetStart().x,a.GetEnd().x)<105500000]
assert len(old)==4
for a in old:b.Remove(a)
points=[(3.30,0),(4.65,-1.35),(18.375,-1.35),(18.375,-2.45),(31.85,-2.45)]
for a,c in zip(points,points[1:]):edge(a,c)
k.ZONE_FILLER(b).Fill(b.Zones());k.SaveBoard(str(p),b)
