from geometry import cache
import sys,subprocess,concurrent.futures
cache.mkdir(parents=True,exist_ok=True)
def task(args):subprocess.run([sys.executable,'-B','static3d.py',*map(str,args)],check=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    list(pool.map(task,[(h,g,24) for h in [2,1] for g in [0,1]]))
