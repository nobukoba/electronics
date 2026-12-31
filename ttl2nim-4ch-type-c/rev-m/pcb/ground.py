"""Run with KiCad 10 python in rev-m/pcb. Supply original board as argv[1]."""
from pathlib import Path
import sys
import pcbnew as k
b=k.LoadBoard(sys.argv[1])
g=b.FindNet('GND')
def pos(x,y):return k.VECTOR2I_MM(90+x,50+y)
def count():
 return sum(isinstance(v,k.PCB_VIA) and v.GetNetname()=='GND' for v in b.GetTracks())
before=count()
for cx in (9,34.75):
 for yc in (17,27,37):
  z=k.ZONE(b)
  z.SetNet(g)
  z.SetLayer(k.B_Cu)
  z.SetPadConnection(k.ZONE_CONNECTION_FULL)
  z.SetLocalClearance(k.FromMM(.2))
  z.SetMinThickness(k.FromMM(.2))
  poly=z.Outline()
  poly.NewOutline()
  for dx,dy in [(-4,-2.8),(4,-2.8),(4,2.8),(-4,2.8)]:
   p=pos(cx+dx,yc+dy)
   poly.Append(p.x,p.y)
  b.Add(z)
  for x in (cx-1.4,cx,cx+1.4):
   for y in (yc-1.95,yc+1.95):
    v=k.PCB_VIA(b)
    v.SetNet(g)
    v.SetPosition(pos(x,y))
    v.SetWidth(k.FromMM(.6))
    v.SetDrill(k.FromMM(.3))
    b.Add(v)
print(before,count())
assert count()==before+36
for item in b.GetDrawings():
 if isinstance(item,k.PCB_TEXT) and item.GetText()=='TTL2NIM M':
  item.SetText('TTL2NIM MG')
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard('ttl2nim-mg.kicad_pcb',b)
