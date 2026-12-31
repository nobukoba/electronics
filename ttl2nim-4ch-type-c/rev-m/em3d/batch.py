from pathlib import Path
import sys,os,subprocess,concurrent.futures
def run(job):
    md,src=job
    name=md+str(src)
    if Path(name+'.npz').exists() or Path(name).exists():return
    with open(name+'.log','w') as f:
        rc=subprocess.call([sys.executable,'-u','model.py',md,str(src)],stdout=f,stderr=subprocess.STDOUT)
    print(name,rc,flush=True)
if __name__=='__main__':
    todo=[('fine',s) for s in (3,12)]+[('full',s) for s in [3,12,1,5,7,9,11,13,15,2,4,6,8,10,14,16]]+[('bare',s) for s in (3,12)]
    with concurrent.futures.ThreadPoolExecutor(int(os.getenv('JOBS','14'))) as ex:
        list(ex.map(run,todo))
