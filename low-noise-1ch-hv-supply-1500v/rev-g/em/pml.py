from geometry import cache
import subprocess,os,sys,concurrent.futures
def run(j):
    case='p'+'-'.join(map(str,j))
    with (cache/(case+'.log')).open('w') as log:
        subprocess.run([sys.executable,'-B','wave.py',*map(str,j),'pml'],stdout=log,stderr=subprocess.STDOUT,check=True)
    print(case,flush=True)
cache.mkdir(parents=True,exist_ok=True)
jobs=[(4,g,i,40) for i in [1,0,2,3,4] for g in [0,1]]+[(2,g,i,24) for i in [0,1,2,3,4] for g in [0,1]]
with concurrent.futures.ThreadPoolExecutor(int(os.getenv('JOBS','6'))) as pool:list(pool.map(run,jobs))
