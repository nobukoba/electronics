import pcbnew as k,json
b=k.LoadBoard('../q21/sg32.kicad_pcb')
pads=[]
for p in b.GetPads():
 bb=p.GetBoundingBox()
 pads.append([p.GetNetname(),*[v/1e6 for v in [bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom()]],p.GetShape()==k.PAD_SHAPE_CIRCLE,p.GetParentFootprint().GetReference(),p.IsOnLayer(k.B_Cu)])
json.dump(pads,open('pads.json','w'))

