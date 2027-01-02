import csv,pcbnew as k,math
def read(f):
 b=k.LoadBoard(f)
 def xy(p):return (p.x,p.y)
 t=sorted((p.GetNetname(),xy(p.GetStart()),xy(p.GetEnd()),p.GetLayer(),p.GetWidth(k.F_Cu) if isinstance(p,k.PCB_VIA) else p.GetWidth()) for p in b.GetTracks())
 m=sorted((c.GetReference(),xy(c.GetPosition()),c.GetOrientationDegrees(),sorted((p.GetNumber(),p.GetNetname(),xy(p.GetPosition())) for p in c.Pads())) for c in b.GetFootprints() if not c.GetReference().startswith('H'))
 return t,m
t,m=read('KiCad/M62V.kicad_pcb')
assert (t,m)==read('../M62U/KiCad/M62U.kicad_pcb')
print('tracks incl vias',len(t),'unchanged footprints',len(m))
def rows(f):
 a=list(csv.reader(open(f)))[1:]
 return {r:(round(float(x),5),round(float(y),5),s,d) for r,x,y,s,d in a}
c=rows('M62V-CPL.csv')
assert c=={r:(round(x+1.15,5),round(y+2.3,5),s,d) for r,(x,y,s,d) in rows('../M62U/M62U-CPL.csv').items()}
print('CPL shift verified',len(c))
b=k.LoadBoard('KiCad/M62V.kicad_pcb')
for r in ['H1','H2','H3','H4']:
 q=b.FindFootprintByReference(r).GetPosition()
 def dist(f):
  g=k.SHAPE_POLY_SET()
  for p in f.Pads():p.TransformShapeToPolygon(g,k.F_Cu,0,1000,k.ERROR_OUTSIDE)
  return round(g.Distance(q)/1e6,4),f.GetReference()
 print(r,'closest other pad',min(dist(f) for f in b.GetFootprints() if not f.GetReference().startswith('H')))
