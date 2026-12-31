import pcbnew as k
import csv
from pathlib import Path
b=k.BOARD()
def pt(x,y):return k.VECTOR2I_MM(100+x,70+y)
corners=[(0,0),(49.5,0),(49.5,54),(0,54)]
for a,c in zip(corners,corners[1:]+corners[:1]):
 s=k.PCB_SHAPE(b);s.SetShape(k.SHAPE_T_SEGMENT);s.SetLayer(k.Edge_Cuts);s.SetStart(pt(*a));s.SetEnd(pt(*c));s.SetWidth(k.FromMM(.05));b.Add(s)
with open('holes.csv','w',newline='') as fp:
 w=csv.writer(fp,lineterminator='\n')
 w.writerow('reference PCB_from_left PCB_from_power_edge case_from_left case_from_power_edge hole_mm'.split())
 for i,(x,y) in enumerate([(2.25,2.25),(2.25,51.75),(47.25,2.25),(47.25,51.75)],1):
  f=k.FootprintLoad('C:/Program Files/KiCad/10.0/share/kicad/footprints/MountingHole.pretty','MountingHole_2.5mm')
  f.SetReference('H'+str(i));f.SetPosition(pt(x,y));f.Reference().SetVisible(False);f.Value().SetVisible(False);f.SetAttributes(k.FP_EXCLUDE_FROM_BOM|k.FP_EXCLUDE_FROM_POS_FILES);b.Add(f)
  w.writerow([f.GetReference(),x,y,round(x+4.34,3),round(y+2.5,3),2.5])
p='M61-mechanical-only.kicad_pcb'
k.SaveBoard(p,b)
b=k.LoadBoard(p)
assert len(b.GetFootprints())==4
for f in b.GetFootprints():
 pad=list(f.Pads())[0];a=pad.GetPosition()
 assert abs(a.x-124750000)==22500000 and abs(a.y-97000000)==24750000 and pad.GetDrillSizeX()==2500000
 print(f.GetReference(),a,pad.GetDrillSizeX())
