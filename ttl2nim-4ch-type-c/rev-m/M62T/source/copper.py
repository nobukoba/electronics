import pcbnew as k,json
b=k.LoadBoard('KiCad/M62T.kicad_pcb')
def xy(a):return [round(a.x/1e6-85.125,5),round(a.y/1e6-44.05,5)]
items=[]
for f in b.GetFootprints():
 for pad in f.Pads():
  if not pad.IsOnLayer(k.F_Cu):continue
  a=k.SHAPE_POLY_SET()
  pad.TransformShapeToPolygon(a,k.F_Cu,0,1000,k.ERROR_OUTSIDE)
  c=a.COutline(0)
  items.append([f.GetReference()+'-'+pad.GetNumber(),pad.GetNetname(),*xy(pad.GetPosition()),[xy(c.CPoint(i)) for i in range(c.PointCount())],pad.GetDrillSize().x/1e6])
json.dump(items,open('pads.json','w'))
