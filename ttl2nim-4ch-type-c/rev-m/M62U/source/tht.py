import json,shapely as sh
P=[(r,n,x,y,sh.Polygon(pts)) for r,n,x,y,pts,h in json.load(open('pads.json'))]
import csv
rows=[]
for r,n,x,y,q in P:
 if r.split('-')[0] not in ['J'+str(k) for k in range(1,9)]:continue
 for s,m,X,Y,z in P:
  if s.startswith('J'):continue
  g=q.distance(z)
  if g<4.6:rows.append((round(g,5),r,x,y,s,X,Y))
rows.sort()
print(len(rows),rows[:3],rows[-2:])
with open('tht.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('gap_mm tht tht_x tht_y smd smd_x smd_y'.split());w.writerows(rows)
