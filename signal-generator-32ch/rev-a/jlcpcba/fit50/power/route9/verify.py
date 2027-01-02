import re,zipfile,json,csv,hashlib
from pathlib import Path
from gerbonara import GerberFile
z=zipfile.ZipFile('SG32-FIT50-ROUTE9-DFM-ONLY.zip')
old=zipfile.ZipFile('initial.zip') if Path('initial.zip').exists() else None
for n in z.namelist():
 if old and not n.endswith(('gto','gbo')):
  def coords(q):
   if n.endswith('.drl'):return sorted(l for l in q.read(n).splitlines() if l.startswith((b'X',b'T')))
   return sorted((type(o).__name__,o.polarity_dark,o.bounding_box(),getattr(o,'x1',0),getattr(o,'y1',0),getattr(o,'x2',0),getattr(o,'y2',0)) for o in GerberFile.from_string(q.read(n).decode()).objects)
  assert coords(z)==coords(old),n
for n in ['SG32-FIT50-ROUTE9-DFM-ONLY.zip','SG32-ROUTE9-QUOTE.zip','BOM-without-J1.csv','CPL-FIT50.csv']:
 print(n,hashlib.sha256(Path(n).read_bytes()).hexdigest())
b,c=[list(csv.DictReader(open(f))) for f in ['BOM-without-J1.csv','CPL-FIT50.csv']]
a=[v for row in b for v in re.split(r'[, ]+',row['Designator']) if v]
p=[row['Designator'] for row in c]
assert len(set(a))==len(a)==len(set(p))==len(p)==138 and set(a)==set(p) and 'J1' not in p and all(r['Layer']=='Top' for r in c)
print(len(b),len(p))
for filename in ['audit.py','u1.py']:
 for name in ['SG32-FIT50-ROUTE9-DFM-ONLY.zip','SG32-ROUTE9-QUOTE.zip']:
  exec(Path(filename).read_text(encoding='utf-8-sig').replace('SG32-FIT50-ROUTE9-DFM-ONLY.zip',name),{})
exec(Path('viacheck.py').read_text(encoding='utf-8-sig'),{})
