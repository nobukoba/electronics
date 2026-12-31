"""Run separately so the 19 port datasets remain untouched."""
from pathlib import Path
import sys,os,shutil
root=Path.cwd()
tmp=root/'mapped'
tmp.mkdir(exist_ok=False)
for p in ['voxel.py','geometry.csv','base.stl','lid.stl']:
 shutil.copy(root/p,tmp/p)
code=(root/'model.py').read_text(encoding='utf-8-sig').replace('source in (3,12)','source==5').replace('[1e9,4e9]','[1e9,3.44e9]')
(tmp/'model.py').write_text(code,encoding='utf8')
os.chdir(tmp)
os.environ.update(STEPS='52000',FIELDS='1',THREADS='1')
__file__=str(tmp/'model.py')
sys.argv=[__file__,'full','5']
exec(code,globals())
