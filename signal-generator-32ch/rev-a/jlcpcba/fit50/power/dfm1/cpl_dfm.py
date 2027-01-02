import pcbnew as k,csv
from pathlib import Path
def fp(file):
 b=k.LoadBoard(str(Path(file).resolve()))
 return {f.GetReference():(k.ToMM(f.GetPosition().x)-100,k.ToMM(f.GetPosition().y)-60,f.GetOrientationDegrees(),f.GetValue()) for f in b.GetFootprints()}
old=fp('../../../q30/sg32.kicad_pcb')
cur=fp('sg32.kicad_pcb')
lines=list(csv.reader(open('../../../q30/CPL-Q30.csv')))
parts={r[0]:r for r in lines[1:]}
refs=[r.strip() for row in list(csv.reader(open('BOM-without-J1.csv')))[1:] for r in row[1].split(',')]
print(set(refs)-set(parts),set(parts)-set(refs))
assert len(refs)==len(set(refs))==136 and 'J1' not in refs
rows=[]
for r in refs:
 ref='C8' if r=='C77' else r
 _,u,v,side,angle=parts[ref]
 x,y,t,value=old[ref]
 X,Y,T,val=cur[r]
 dx,dy=float(u)-x,float(v)-(59.6-y)
 if abs(T-t)>0 and abs(dx)+abs(dy)>.00001:print('offset rotation',r,dx,dy)
 assert abs(T-t)<.001 or abs(dx)+abs(dy)<.00001
 assert value==val,(r,value,val)
 row=[r,round(X+dx,6),round(50-Y+dy,6),side,round((float(angle)+T-t)%360,6)]
 assert 0<row[1]<75 and 0<row[2]<50 and side=='Top'
 rows.append(row)
 if r in ['U1','J2','J3','C77','U6']:print(row)
with open('CPL-FIT50.csv','w',newline='') as f:csv.writer(f).writerows([lines[0],*rows])
