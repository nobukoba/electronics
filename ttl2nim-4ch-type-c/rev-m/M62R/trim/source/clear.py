import pcbnew as k
from pathlib import Path
b=k.LoadBoard(str(Path("KiCad/M62R.kicad_pcb").resolve()))
def v(x,y):return k.VECTOR2I(round((87.125+x)*1e6),round((46.5+y)*1e6))
print('layer,contours,across_mm,return_mm')
for l in [k.F_Cu,k.In1_Cu,k.In2_Cu,k.B_Cu]:
 s=k.SHAPE_POLY_SET()
 b.ConvertBrdLayerToPolygonalContours(l,s)
 def d(x,y,X,Y):return round(float(s.SquaredDistanceToSeg(k.SEG(v(x,y),v(X,Y))))**.5/1e6,5)
 print(b.GetLayerName(l),s.OutlineCount(),d(4.65,-1.35,18.375,-1.35),d(18.375,-1.35,18.375,-2.45),sep=',')
