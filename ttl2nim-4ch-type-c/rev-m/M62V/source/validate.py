import csv,pcbnew as k,math
b=k.LoadBoard('KiCad/M62V.kicad_pcb')
rows=list(csv.reader(open('M62V-CPL.csv')))[1:]
a=[x.strip() for t in csv.DictReader(open('M62V-BOM.csv')) for x in t['Designator'].split(',')]
assert sorted(a)==sorted(t[0] for t in rows) and len(a)==len(set(a))==115
for r,x,y,l,d in rows:
 f=b.FindFootprintByReference(r);p=f.GetPosition()
 if abs(p.x/1e6-83.975-float(x))>.001 or abs(106.65-p.y/1e6-float(y))>.001:print(r,x,y,p.x/1e6-83.975,106.65-p.y/1e6)
 if l!='Top' or (f.GetOrientationDegrees()-float(d))%360!=0:print(r,d,f.GetOrientationDegrees())
