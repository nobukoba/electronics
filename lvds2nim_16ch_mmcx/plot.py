from pathlib import Path
import pcbnew as k
b=k.LoadBoard(str(Path('lvds16.kicad_pcb').resolve()))
for f in b.GetFootprints():
 for g in f.GraphicalItems():
  if g.GetLayer()!=k.F_SilkS:continue
  r=f.GetReference()
  if r=='U6' and int(g.GetShape())==4:g.Move(k.VECTOR2I(-650000,0))
  if r.startswith('U') and int(g.GetShape())==4:continue
  if r=='J1' and g.GetStart().y>=59000000:continue
  if r.startswith('D') and g.GetStart().y==g.GetEnd().y:continue
  g.SetLayer(k.F_Fab)
k.SaveBoard(str(Path('plot.kicad_pcb').resolve()),b)
