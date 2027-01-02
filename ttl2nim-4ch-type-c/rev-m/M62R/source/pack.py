from pathlib import Path
from zipfile import ZipFile
import hashlib
for name,root,seq in [('gerber',Path('gerbers'),Path('gerbers').glob('M62R-*')),('KiCad',Path('KiCad'),Path('KiCad').rglob('*'))]:
 with ZipFile('M62R-'+name+'.zip','w',8) as z:
  for f in sorted(seq):
   if f.is_file() and not f.name.startswith('M62Q') and f.suffix not in ('.kicad_prl','.gbrjob'):z.write(f,f.relative_to(root))
  print(name,len(z.namelist()))
with ZipFile('../M62Q/M62Q-gerber.zip') as z:
 def clean(s):return [l for l in s.decode().splitlines() if 'date ' not in l and 'CreationDate' not in l and 'ProjectId' not in l]
 for f in z.namelist():
  if clean(z.read(f))!=clean(Path('gerbers',f.replace('M62Q','M62R')).read_bytes()):print('changed',f)
