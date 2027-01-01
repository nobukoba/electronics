import zipfile,csv,math,re,shapely as sh
from shapely.affinity import translate
s=zipfile.ZipFile('dfm/M62M-gerber.zip').read('M62M-F_Paste.gtp').decode()
def aperture(n):
 m=re.search(r'%ADD'+str(n)+r'(\w+),([^*]+)',s)
 if m[1].startswith('FreePoly'):
  t=list(map(float,re.search('%AM'+m[1]+r'\*\s*4,1,9,([^$]+)',s).group(1).strip(',').split(',')))
  return sh.Polygon(list(zip(t[::2],t[1::2])))
 r,*pts=map(float,m[2].split('X'))
 if m[1]=='O':
  h=(pts[0]-r)/2
  return sh.LineString([(0,-h),(0,h)]).buffer(r/2,quad_segs=128)
 assert m[1]=='RoundRect'
 return sh.Polygon(list(zip(pts[::2],pts[1::2]))).buffer(r,quad_segs=128)
shapes=[]
for row in csv.DictReader(open('dfm/paste.csv')):
 n=int(row['Dcode']);a=translate(aperture(n),float(row['x_mm']),float(row['y_mm']))
 assert a.is_valid and abs(a.area-float(row['mm2']))<.00005
 shapes.append((row['ref'],int(row['proposed_um']),a))
assert len(shapes)==256
out=[]
for r in sorted(set(r for r,t,a in shapes if t==80)):
 g=sh.union_all([a for i,t,a in shapes if i==r])
 for d in [g,g.envelope]:
  gap,k=min((d.distance(a),k) for k,t,a in shapes if t==100)
  out.append([r,'apertures' if d is g else 'rectangle',k,round(gap,5),round(gap/2,5)])
with open('dfm/steps.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('ref geometry nearest100 gap_mm max_equal_margin_mm'.split());w.writerows(out)
print(sorted(out,key=lambda r:r[3])[:6])

