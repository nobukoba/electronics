from pathlib import Path
from zipfile import ZipFile
import hashlib
for name,root,seq in [('gerber',Path('gerbers'),Path('gerbers').glob('M62U-*')),('KiCad',Path('KiCad'),Path('KiCad').rglob('*'))]:
 with ZipFile('M62U-'+name+'.zip','w',8) as z:
  for f in sorted(seq):
   if f.is_file() and not f.name.startswith('M62T') and f.suffix not in ('.kicad_prl','.gbrjob'):z.write(f,f.relative_to(root))
  print(name,len(z.namelist()))
