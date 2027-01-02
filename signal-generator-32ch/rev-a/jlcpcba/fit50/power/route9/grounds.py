import pcbnew as k
b=k.LoadBoard('sg32.kicad_pcb')
v=[i for i in b.GetTracks() if isinstance(i,k.PCB_VIA) and i.GetNetname()=='/GND']
z=[i.GetFilledPolysList(i.GetLayer()) for i in b.Zones() if i.GetNetname()=='/GND']
assert len(z)==3 and len(v)==195
for plane in z:print('GND via centers in reference zone',sum(plane.Contains(h.GetPosition()) for h in v))
for r in ['R38','C78']:
 f=b.FindFootprintByReference(r)
 print(r, f.GetPosition(), f.GetOrientationDegrees(), [i.GetNetname() for i in f.Pads()])
