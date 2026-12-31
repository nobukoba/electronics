"""Use KiCad 10 Python. Retain axes and units of receiver/geometry.csv."""
from pathlib import Path
import csv,pcbnew as k
d=Path(__file__).resolve().parent
b=k.LoadBoard(str(d.parent/'pcb/ttl2nim-mgr.kicad_pcb'))
def mm(x):return round(x/1e6,6)
nets={f'{n}{i}' for n in ['IN','LP','Q','SUM','DRV','NIM'] for i in range(1,5)}
rows=[]
for t in b.GetTracks():
 n=t.GetNetname()
 if n not in nets:continue
 assert not isinstance(t,k.PCB_VIA)
 a,c=t.GetStart(),t.GetEnd()
 rows.append([n,'line',mm(a.x),mm(a.y),mm(t.GetWidth()),0,mm(c.x),mm(c.y)])
for f in b.GetFootprints():
 for p in f.Pads():
  n=p.GetNetname()
  if n not in nets:continue
  a=p.GetPosition()
  w,h=p.GetSize().x,p.GetSize().y
  if abs(p.GetOrientationDegrees())%180==90:w,h=h,w
  hole=p.GetDrillSize().x
  rows.append([n,'pth' if hole else 'pad',mm(a.x),mm(a.y),mm(w),mm(h),mm(hole),0])
with (d/'geometry.csv').open('w',newline='') as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow('net kind x y w h endX_or_drill endY'.split())
 out.writerows(sorted(rows))
