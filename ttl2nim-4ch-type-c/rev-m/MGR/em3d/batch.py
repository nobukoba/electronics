"""Use a fresh working directory. Each excitation has its own subdirectory."""
from pathlib import Path
import sys,os,subprocess,concurrent.futures
def job(arg):
 mode,n=arg
 name=mode+str(n)
 if Path(name+'.npz').exists():return
 with open(name+'.log','w') as out:
  result=subprocess.run([sys.executable,'-u','model.py',mode,str(n)],stdout=out,stderr=subprocess.STDOUT,env=dict(os.environ,THREADS='1',STEPS=os.getenv('STEPS','320000')))
 print(name,result.returncode,flush=True)
 result.check_returncode()
jobs=[('full',i) for i in [5,1,2,7,8,3,6,4,11,12,9,13,10,14,15,16]]+[('fine',5),('loss',5),('notvs',5)]
with concurrent.futures.ThreadPoolExecutor(int(os.getenv('JOBS','10'))) as ex:
 list(ex.map(job,jobs[:2]+jobs[-3:-1]+jobs[2:-3]+jobs[-1:]))
