"""Run from a fresh prepared folder. Separate output directories for variants."""
import sys,os,subprocess,concurrent.futures
from pathlib import Path
def job(arg):
 mode,n=arg
 name=mode+str(n)
 if Path(name+'.npz').exists():return
 with open(name+'.log','w') as out:
  result=subprocess.run([sys.executable,'-u','model.py',mode,str(n)],stdout=out,stderr=subprocess.STDOUT,env=dict(os.environ,THREADS='4',STEPS='260000'))
 print(name,result.returncode,flush=True)
 result.check_returncode()
with concurrent.futures.ThreadPoolExecutor(2) as ex:
 list(ex.map(job,[('full',i) for i in [5,12,3,1,7,9,11,13,15,2,4,6,8,10,14,16]]+[('fine',5),('loss',5)]))
