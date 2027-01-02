from pathlib import Path
import shapely as sh,re,zipfile,os
r=Path(os.environ['REV'])/'M62V'
g=zipfile.ZipFile('M62V-gerber.zip')
assert len(g.namelist())==12
def data(ext):return g.read(next(x for x in g.namelist() if x.endswith(ext))).decode().replace('\r','')
def coords(l):
 a,b=re.match(r'X(-?\d+)Y(-?\d+)',l).groups()
 return float(a)*1e-6,float(b)*1e-6
def segs(seq):
 for l in seq:
  if l.startswith('X'):
   q=coords(l)
   if 'D01' in l:yield sh.LineString([p,q])
   p=q
def strokes(ext):
 a=data(ext)
 d=re.search(r'%ADD(\d+)C,0.180000',a)[1]
 segments=list(segs(re.split(r'\nD\d+\*',a.split('\nD'+d+'*\n')[-1])[0].splitlines()))
 return [s for s in segments if any(s.distance(sh.Point(x,y))<3.5 for x in [4,51.8] for y in [4,58.6])]
def mark(ext):
 lines=strokes(ext)
 print(ext,len(lines));assert len(lines)==24
 return sh.union_all(lines).buffer(.09)
h=mark('gto')
assert h.equals(mark('gbo')) and len(h.geoms)==4 and all(len(p.interiors)==1 for p in h.geoms)
print('Matched top/bottom hex outlines, 24 strokes per layer.')
def report(name,m,lim):
 g=h.distance(m)
 print(name,round(g,5))
 assert g>=lim
report('edge',sh.union_all(list(segs(data('gm1').splitlines()))),.25)
pts=[sh.Point(float(a),float(b)) for a,b in re.findall(r'X([\d.]+)Y([\d.]+)',data('NPTH.drl').split('T2\n')[-1])]
assert len(pts)==4 and 'T2C3.400' in data('NPTH.drl')
for q in pts:
 lines=[s for s in strokes('gto') if s.distance(q)<3.5]
 assert len(lines)==6 and all(abs(l.distance(q)-2.75)<.00001 for l in lines)
 print(q, 'across flats',round(2*min(l.distance(q) for l in lines),5))
report('silk inside radius',sh.union_all(pts),2.65)
vias=[sh.Point(float(a),float(b)) for a,b in re.findall(r'X([\d.]+)Y([\d.]+)',data('-PTH.drl').split('T1\n')[-1].split('T2\n')[0])]
assert len(vias)>280
report('via drill',sh.union_all(vias).buffer(.15),.18)
for ext in ['gts','gbs']:
 shapes=[]
 for l in data(ext).splitlines():
  if l.startswith('%ADD'):continue
  if re.fullmatch(r'D\d+\*',l):d=l[1:-1]
  if l.startswith('X') and 'D03' in l:
   x,y=coords(l)
   if min(p.distance(sh.Point(x,y)) for p in pts)>7:continue
   k,z=re.search('%ADD'+d+r'(\w+),([^*]+)',data(ext)).groups()
   v=list(map(float,z.split('X')))
   if k=='C':a=b=v[0]/2
   elif k=='RoundRect':a=v[0]+abs(v[1]);b=v[0]+abs(v[2])
   elif k in ['O','R']:a,b=v[0]/2,v[1]/2
   else:raise ValueError(k)
   shapes.append(sh.box(x-a,y-b,x+a,y+b))
 assert len(shapes)>=4
 report(ext+' mask bounds',sh.union_all(shapes),.18)
