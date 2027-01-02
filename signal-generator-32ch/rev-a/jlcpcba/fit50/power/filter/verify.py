import pcbnew as k,math
b=k.LoadBoard('sg32.kicad_pcb')
zones=[z for z in b.Zones() if z.GetNetname()=='/GND']
vias=[t for t in b.GetTracks() if isinstance(t,k.PCB_VIA)]
gv=[t for t in vias if t.GetNetname()=='/GND']
assert len(zones)==3 and all(z.GetFilledPolysList(z.GetLayer()).Contains(t.GetPosition()) for z in zones for t in gv)
assert all(t.GetDrillValue()==300000 and t.GetWidth(k.F_Cu)==510000 for t in vias)
print(len(vias),'vias',len(gv),'GND, all on 3 planes')
for n in ['C77','R19','R20']:
 for pad in b.FindFootprintByReference(n).Pads():
  a=pad.GetBoundingBox()
  d=min(math.hypot(max(0,a.GetX()-t.GetPosition().x,t.GetPosition().x-a.GetRight()),max(0,a.GetY()-t.GetPosition().y,t.GetPosition().y-a.GetBottom()))/1e6-.255 for t in vias)
  print(n,pad.GetNetname(),'via land gap mm',round(d,4))
  assert d>.1
date,=[t for t in b.GetDrawings() if isinstance(t,k.PCB_TEXT) and t.GetText()=='Jan. 2, 2027']
assert date.GetLayer()==k.B_SilkS and date.IsMirrored()
credit,=[t for t in b.GetDrawings() if isinstance(t,k.PCB_TEXT) and t.GetText()=='By NK & Codex']
assert credit.GetLayer()==k.B_SilkS and credit.IsMirrored()
assert sum(1 for t in b.GetDrawings() if isinstance(t,k.PCB_SHAPE) and t.GetLayer()==k.B_SilkS)==5
