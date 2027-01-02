import zipfile,hashlib
from pathlib import Path
with zipfile.ZipFile('../M62R-gerber.zip') as z, zipfile.ZipFile('M62R-trim-test.zip','w',8) as test:
 for n in z.namelist():
  raw=z.read(n)
  if n.endswith('.gm1'):raw=Path('gerbers',n).read_bytes()
  elif n.endswith(('.gtl','.gbl','.g1','.g2','.gtp','.gbo','.gts','.gbs')):
   def norm(b):return [l for l in b.splitlines() if b'CreationDate' not in l and b'date ' not in l]
   assert norm(raw)==norm(Path('gerbers',n).read_bytes()),n
  test.writestr(n,raw)
print(hashlib.sha256(Path('M62R-trim-test.zip').read_bytes()).hexdigest())
