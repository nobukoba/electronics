"""Require the actual local KiCad geometry before reusing the comparison."""
import pcbnew as k
from pathlib import Path
from hashlib import sha256
p=Path('../sg32.kicad_pcb')
b=k.LoadBoard(str(p))
def xy(v):return (round(v.x/1e6-41-100,6),round(v.y/1e6-28-60,6))
c=b.FindFootprintByReference('C62')
assert xy(c.GetPosition())==(0,0)
assert {pad.GetNetname():xy(pad.GetPosition()) for pad in c.Pads()}=={'/GND':(-1.475,0),'/2V5':(1.475,0)}
assert all((pad.GetSize().x,pad.GetSize().y)==(1150000,2700000) for pad in c.Pads())
vias={xy(t.GetPosition()):t for t in b.GetTracks() if isinstance(t,k.PCB_VIA)}
links=set()
for t in b.GetTracks():
 if isinstance(t,k.PCB_VIA):continue
 links.add((t.GetNetname(),b.GetLayerName(t.GetLayer()),t.GetWidth(),frozenset([xy(t.GetStart()),xy(t.GetEnd())])))
for net,start,via in [('/GND',(-1.475,0),(-.375,0)),('/GND',(-1.475,0),(-2.575,0)),('/2V5',(1.475,0),(2.575,0)),('/2V5',(1.475,0),(.41254,.44009))]:
 t=vias[via]
 assert t.GetNetname()==net and t.GetDrillValue()==300000 and t.GetWidth(k.F_Cu)==510000
 assert (net,'F.Cu',380000,frozenset([start,via])) in links
assert ('/2V5','In3.Cu',650000,frozenset([(.41254,.44009),(2.575,0)])) in links
print('PASS C62 pads, 4 vias, F.Cu and In3 escapes',sha256(p.read_bytes()).hexdigest())
