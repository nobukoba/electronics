from pathlib import Path
import json,re,zipfile,hashlib,csv,sys
profile=[(0,0),(3.30,0),(5.50,-2.20),(18.10,-2.20),(18.35,-2.45),(31.85,-2.45),(34.30,0),(49.5,0)]
if __name__=='__main__':
 import pcbnew as k
 with zipfile.ZipFile('../M62Q/M62Q-KiCad.zip') as z:
  for ext in ['pcb','sch','pro']:
   p=Path('KiCad/M62R.kicad_'+ext)
   p.write_bytes(z.read('M62Q.kicad_'+ext).replace(b'M62Q',b'M62R'))
 p=Path('KiCad/M62R.kicad_pcb').resolve()
 b=k.LoadBoard(str(p))
 old=next(t for t in b.GetDrawings() if isinstance(t,k.PCB_SHAPE) and t.GetLayer()==k.Edge_Cuts and t.GetStart().y==t.GetEnd().y==46500000)
 def v(x,y):return k.VECTOR2I(round((x+87.125)*1e6),round((y+46.5)*1e6))
 for a,c in zip(profile,profile[1:]):
  s=k.PCB_SHAPE(b);s.SetShape(k.SHAPE_T_SEGMENT);s.SetLayer(k.Edge_Cuts);s.SetWidth(old.GetWidth());s.SetStart(v(*a));s.SetEnd(v(*c));b.Add(s)
 b.Remove(old)
 k.ZONE_FILLER(b).Fill(b.Zones());k.SaveBoard(str(p),b)
 print(b.GetBoardEdgesBoundingBox().GetSize())
 for ext in ('BOM','CPL'):Path('M62R-'+ext+'.csv').write_bytes(Path('../M62Q/M62Q-'+ext+'.csv').read_bytes())
