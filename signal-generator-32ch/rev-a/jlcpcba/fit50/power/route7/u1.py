import zipfile,gerbonara
z=zipfile.ZipFile('SG32-FIT50-ROUTE7B-DFM-ONLY.zip')
for suffix,d in [('gtl',.4),('gts',.5),('gtp',.4)]:
 n,=[n for n in z.namelist() if n.endswith(suffix)]
 grid={(48.5+i,20.1+j) for i in range(14) for j in range(14)}
 fs=[o for o in gerbonara.rs274x.GerberFile.from_string(z.read(n).decode()).objects if type(o).__name__=='Flash' and (round(o.x,6),round(o.y,6)) in grid]
 assert len(fs)==196 and len({(f.x,f.y) for f in fs})==196
 assert all(round(f.aperture.diameter,6)==d for f in fs)
 print(n,len(fs),d)
