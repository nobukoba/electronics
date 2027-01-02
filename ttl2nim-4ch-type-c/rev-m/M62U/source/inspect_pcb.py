import pcbnew as k
b=k.LoadBoard('KiCad/M62U.kicad_pcb')
holes={f.GetReference():f.GetPosition() for f in b.GetFootprints() if f.GetReference().startswith('H')}
print(list(holes))
for l in [k.F_Cu,k.In1_Cu,k.In2_Cu,k.B_Cu,k.F_SilkS,k.B_SilkS,k.F_Paste]:
 s=k.SHAPE_POLY_SET();b.ConvertBrdLayerToPolygonalContours(l,s)
 print(b.GetLayerName(l),s.OutlineCount(),[round(s.Distance(pt)/1e6,4) for pt in holes.values()])
