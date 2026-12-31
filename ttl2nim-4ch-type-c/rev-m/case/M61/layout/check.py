import FreeCAD as A,Part,json,csv
a=Part.read('layout/M61A-fit.step')
parts=json.load(open('layout.json'))['parts']
shapes=Part.makeCompound(a.Solids[:10]+a.Solids[11:])
rows=[]
for r,(x,y,deg,bb,p) in parts.items():
 if r.startswith(('H','J','TP')):continue
 w,d,h=(3.1,3,1.7) if r[0]=='U' else (3.8,1.9,1.3) if r=='D1' else (1.1,.7,.65) if r[0]=='D' else (1.7,.9,1.2)
 if deg%180:w,d=d,w
 box=Part.makeBox(w,d,h,A.Vector(x-2.875-w/2,51-y-d/2,7.1))
 gap=box.distToShape(shapes)[0]
 rows.append([r,x,y,w,d,h,round(gap,5)])
print(sorted(rows,key=lambda x:x[-1])[:8])
with open('clearance.csv','w',newline='') as fp:
 w=csv.writer(fp,lineterminator='\n');w.writerow('ref x y width depth height gap_mm'.split());w.writerows(rows)
