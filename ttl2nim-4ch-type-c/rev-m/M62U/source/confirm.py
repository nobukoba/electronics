from pathlib import Path
import shapely as sh,re,zipfile,os
r=Path(os.environ['REV'])/'M62U'
old=zipfile.ZipFile('previous-gerber.zip')
g=zipfile.ZipFile('M62U-gerber.zip')
assert len(g.namelist())==12
assert all(g.read(f)==old.read(f) for f in old.namelist() if not f.endswith('gbo'))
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
def mark(ext):
 a=data(ext)
 d=re.search(r'%ADD(\d+)C,0.150000',a)[1]
 lines=list(segs(a.split('\nD'+d+'*\n')[-1].splitlines()))
 print(ext,d,len(lines));assert len(lines)==25
 return sh.union_all(lines).buffer(.075)
h=mark('gto')
assert h.equals(mark('gbo'))
print('Matched top/bottom hex outlines, 25 strokes per layer. Non-silk layers identical.')
def report(name,m,lim):
 g=h.distance(m)
 print(name,round(g,5))
 assert g>=lim
report('edge',sh.union_all(list(segs(data('gm1').splitlines()))),.25)
pts=[sh.Point(float(a),float(b)) for a,b in re.findall(r'X([\d.]+)Y([\d.]+)',data('NPTH.drl').split('T1\n')[-1].split('T2\n')[0])]
assert len(pts)==4
report('rotation',sh.union_all(pts),3)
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
