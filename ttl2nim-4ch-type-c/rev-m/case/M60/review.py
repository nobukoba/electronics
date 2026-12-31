import csv,sys
from pathlib import Path
rows=[]
for r in csv.DictReader(open(sys.argv[1])):
 ref=r['Designator']
 if ref=='J9':continue
 x=float(r['Mid X'])-.7;y=float(r['Mid Y'])-3
 w,h=(4.1,3.55) if ref.startswith('U') else (4.55,2.25) if ref=='D1' else (1.3,.9) if ref.startswith('D') else (3,1.5)
 if float(r['Rotation'])%180:w,h=h,w
 for target,x1,x2,y1,y2 in [('DC',17.925,28.325,40.9,52.5),('USB',2.505,12.245,45.17,52.25)]:
  gap=round(max(x1-x-w/2,x-w/2-x2,y1-y-h/2,y-h/2-y2),3)
  if gap<.5:rows.append([ref,target,round(x,4),round(y,4),w,h,gap])
with open('review.csv','w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('reference target x y width height signed_axis_gap_mm'.split());w.writerows(rows)
print(rows)
