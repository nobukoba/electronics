import sys,json,pcbnew as k
from pathlib import Path
from reroute import xy
for file in sys.argv[1:]:
 b=k.LoadBoard(file)
 tracks=[];pads=[];vias=[]
 for f in b.GetFootprints():
  for p in f.Pads():
   g=k.SHAPE_POLY_SET()
   p.TransformShapeToPolygon(g,k.F_Cu,0,500,k.ERROR_OUTSIDE)
   for i in range(g.OutlineCount()):
    r=g.Outline(i)
    pads.append([p.GetNetname(),f.GetReference()+'.'+p.GetNumber(),p.GetAttribute()==k.PAD_ATTRIB_SMD,[xy(r.CPoint(j)) for j in range(r.PointCount())]])
 for t in b.GetTracks():
  if isinstance(t,k.PCB_VIA):
   vias.append([t.GetNetname(),xy(t.GetPosition()),t.GetWidth(k.F_Cu)/2e6,t.GetDrillValue()/2e6])
  else:
   assert t.Type()==k.PCB_TRACE_T
   tracks.append([t.GetNetname(),b.GetLayerName(t.GetLayer()),xy(t.GetStart()),xy(t.GetEnd()),t.GetWidth()/1e6])
 Path(file).with_suffix('.json').write_text(json.dumps([tracks,pads,vias]))
# Project each non-GND track onto the nearest reference plane.
for file in sys.argv[1:]:
 b=k.LoadBoard(file)
 planes={b.GetLayerName(z.GetLayer()):z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetNetname()=='/GND'}
 refs={'F.Cu':'In1.Cu','In3.Cu':'In2.Cu','B.Cu':'In4.Cu'}
 import math
 holes=[xy(t.GetPosition()) for t in b.GetTracks() if isinstance(t,k.PCB_VIA)]
 missing=[]
 for t in b.GetTracks():
  if isinstance(t,k.PCB_VIA) or t.GetNetname()=='/GND':continue
  a,c=xy(t.GetStart()),xy(t.GetEnd())
  count=math.ceil(math.dist(a,c)/.05)
  for i in range(count+1):
   q=tuple(u+(v-u)*i/count for u,v in zip(a,c))
   p=k.VECTOR2I(round((q[0]+100)*1e6),round((q[1]+60)*1e6))
   if not planes[refs[b.GetLayerName(t.GetLayer())]].Contains(p) and min(math.dist(q,h) for h in holes)>.55:
    missing.append((t.GetNetname(),tuple(round(u,3) for u in q)))
 print(file,'reference openings outside via radius 0.55 mm',len(missing),set(n for n,q in missing),min(missing,default=None),max(missing,default=None))
