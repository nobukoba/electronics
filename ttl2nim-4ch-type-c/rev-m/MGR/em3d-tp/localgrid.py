"""Paired IN3 control with extra grid lines concentrated at the nine pads."""
import os,sys,shutil,subprocess
from pathlib import Path
tag=sys.argv[1]
assert tag in ('before','after')
wd=Path(tag)
wd.mkdir(exist_ok=True)
for p in ['base.stl','lid.stl','geometry.csv','pads.py','pads.csv','voxel.py','dump.py']:
    shutil.copy(p,wd/p)
code=Path('model.py').read_text(encoding='utf-8-sig')
code=code.replace(' print(dim,len(a)',""" if dim in 'xy':
    for row in csv.DictReader(open('pads.csv')):
        center=float(row[dim])
        for v in [center,center-.48,center+.48,center-.24,center+.24,float(row['via_'+dim])]:
            if np.min(abs(a-v))>=.165:a=np.sort(np.append(a,v))
 print(dim,len(a)""")
if tag=='before':code=code.replace("exec((root/'pads.py').read_text(encoding='utf-8-sig'))",'')
(wd/'model.py').write_text(code,encoding='utf8')
cmd=['dump.py','full'] if 'setup' in sys.argv else ['model.py','full','5']
with open(wd/('setup.log' if 'setup' in sys.argv else 'full5.log'),'w') as f:
    subprocess.run([sys.executable,'-u',*cmd],cwd=wd,stdout=f,stderr=subprocess.STDOUT,check=True,env=dict(os.environ,THREADS='1',STEPS='52000'))
