import os,sys,shutil,subprocess,concurrent.futures as cf
from pathlib import Path
ref=Path('../linked/tp_high')
def run(name):
 p=Path(name);p.mkdir(exist_ok=True)
 for fn in 'base.stl lid.stl geometry.csv linked.json layout.json model.py voxel.py'.split():
  shutil.copyfile(ref/fn,p/fn)
 def patch(fn,old,new):
  path=p/fn;s=path.read_text(encoding='utf-8-sig')
  assert s.count(old)==1
  path.write_text(s.replace(old,new),encoding='utf8')
 if name=='lid_off':patch('voxel.py',"['base','lid']","['base']")
 elif name=='low_C':patch('model.py','16.075,y,.42','16.075,y,.20')
 elif name=='loaded':
  patch('model.py','ports=[]',"""# Diagnostic only. Not a DC circuit.
for n,x,y in [('VCMP',23,25.675),('VAMP',26.5,26.9),('VNEG',32.575,24.325)]:
 load=cs.AddLumpedElement('load'+n,ny=2,caps=True)
 load.SetResistance(5)
 load.AddBox([x,y,-1.39],[x,y,-.21],priority=19)
ports=[]""")
 else: raise ValueError(name)
 with open(p/'full3.log','w') as log:
  subprocess.run([sys.executable,'-u','model.py','full','3'],cwd=p,env=dict(os.environ,STEPS='150000',THREADS='2'),stdout=log,stderr=subprocess.STDOUT,check=True)
 print(name,'done',flush=True)
with cf.ThreadPoolExecutor(3) as pool:list(pool.map(run,sys.argv[1:] or ['low_C','lid_off','loaded']))
