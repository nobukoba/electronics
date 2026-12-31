"""Reproduce the two Yee-grid PEC dumps from the study folder."""
import sys
from pathlib import Path
p=Path('model.py').resolve()
source=p.read_text(encoding='utf-8-sig').split('cs.Write2XML')[0].replace('path=Path(name).resolve()', "path=Path('pec'+mode).resolve()")
sys.argv=['model.py',sys.argv[1],'5']
exec(source,globals())
fd.Write2XML(str(path/'fdtd.xml'))
fd.Run(str(path),setup_only=True,debug_PEC=True,debug_CSX=True,numThreads=1)
