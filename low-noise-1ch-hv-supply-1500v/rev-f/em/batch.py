from geometry import cache
from concurrent.futures import ThreadPoolExecutor
import sys,subprocess,os
cache.mkdir(parents=True,exist_ok=True)
jobs=[(h,g,s,24) for h in (4,2) for s in range(5) for g in (0,1)]+[(4,g,0,40) for g in (0,1)]
def calc(j):
    key='w'+'-'.join(map(str,j))
    with (cache/(key+'.log')).open('w') as log:
        subprocess.run([sys.executable,'-B','wave.py',*map(str,j)],stdout=log,stderr=subprocess.STDOUT,check=True)
    print(key,flush=True)
with ThreadPoolExecutor(int(os.getenv('JOBS','6'))) as pool:list(pool.map(calc,jobs))
