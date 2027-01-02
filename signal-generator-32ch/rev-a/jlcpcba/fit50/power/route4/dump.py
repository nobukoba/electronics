import sys;sys.path.insert(0,'../filter')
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
