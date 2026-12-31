"""Run from rev-m/pcb with KiCad Python. Draw connector rows in top view."""
import pcbnew as k
from pathlib import Path
a,b=[k.LoadBoard(s+'.kicad_pcb') for s in ('ttl2nim-4ch-type-c','ttl2nim-mg')]
def tracks(board):
 return sorted((t.GetNetname(),t.GetLayer(),*t.GetStart(),*t.GetEnd(),t.GetWidth()) for t in board.GetTracks() if not isinstance(t,k.PCB_VIA))
def parts(board):
 return sorted((f.GetReference(),f.GetValue(),*f.GetPosition(),f.GetOrientationDegrees(),sorted((p.GetNumber(),*p.GetPosition(),p.GetNetname()) for p in f.Pads())) for f in board.GetFootprints())
def vias(board):
 return {(t.GetNetname(),*t.GetPosition(),t.GetWidth(k.F_Cu),t.GetDrillValue()) for t in board.GetTracks() if isinstance(t,k.PCB_VIA)}
assert tracks(a)==tracks(b) and parts(a)==parts(b)
added=vias(b)-vias(a)
assert vias(a)<=vias(b) and len(added)==36 and all(v[0]=='GND' for v in added)
zones=[z for z in b.Zones() if z.GetLayer()==k.B_Cu and z.GetNetname()=='GND']
assert len(zones)==6
print(len(parts(b)),len(tracks(b)),len(added))
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 46 48" width="690" height="720" font-family="sans-serif" fill="#173550">',
 '<rect width="46" height="48" fill="#f4f8fc"/>',
 '<text x="2" y="2.8" font-size="1.6" font-weight="bold">MG   /   LEMO ground stitching</text>',
 '<text x="2" y="4.6" font-size="1">Top view   ·   B.Cu in green   ·   added vias in blue</text>',
 '<g transform="translate(1.125 -2)">']
def circle(x,y,r,c):
 svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
for z in zones:
 bb=z.GetBoundingBox()
 x,y=bb.GetX()/1e6-90,bb.GetY()/1e6-50
 svg.append(f'<rect x="{x}" y="{y}" width="{bb.GetWidth()/1e6}" height="{bb.GetHeight()/1e6}" fill="#b2e4cf"/>')
for n,x,y,w,d in vias(b):
 x1,y1=x/1e6-90,y/1e6-50
 if 14<=y1<=40 and (5<=x1<=13 or 30.75<=x1<=38.75):
  circle(x1,y1,.35,'#006aff' if (n,x,y,w,d) in added else '#708b98')
  circle(x1,y1,.13,'white')
for i in range(1,9):
 f=b.FindFootprintByReference('J'+str(i))
 for p in f.Pads():
  x,y=p.GetPosition()
  circle(x/1e6-90,y/1e6-50,.85,'#38536a' if p.GetNetname()=='GND' else '#e98223')
  circle(x/1e6-90,y/1e6-50,.45,'white')
 x,y=f.GetPosition()
 label=('IN '+str(i)) if i<=4 else ('NIM '+str(i-4))
 svg.append(f'<text x="{14.5 if i<=4 else 25}" y="{y/1e6-49.5}" font-size="1.35">{label}</text>')
svg.append('</g></svg>')
Path('ground.svg').write_text('\n'.join(svg),encoding='utf-8')
