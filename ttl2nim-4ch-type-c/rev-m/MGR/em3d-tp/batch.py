"""Run in a fresh directory after prepare.py and extract_pads.py."""
from pathlib import Path
import sys,os,subprocess,concurrent.futures
def job(arg):
 mode,n=arg
 name=mode+str(n)
 if Path(name+'.npz').exists():return
 limit={'fine':78000,'loss':240000,'fineloss':64000,'floating':120000,'loaded':120000}.get(mode,192000)
 with open(name+'.log','w') as out:
  result=subprocess.run([sys.executable,'-u','model.py',mode,str(n)],stdout=out,stderr=subprocess.STDOUT,env=dict(os.environ,THREADS='1',STEPS=str(limit)))
 print(name,result.returncode,flush=True)
 result.check_returncode()
jobs=[('loss',5),('fine',5),('fineloss',5)]+[('full',i) for i in [5,3,1,2,7,8,4,6,11,12,9,13,10,14,15,16]]+[('floating',5),('loaded',5)]
with concurrent.futures.ThreadPoolExecutor(int(os.getenv('JOBS','12'))) as ex:
 list(ex.map(job,jobs))
