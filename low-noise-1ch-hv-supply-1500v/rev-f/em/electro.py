from geometry import cache
import sys,subprocess,concurrent.futures
cache.mkdir(parents=True,exist_ok=True)
def task(args):subprocess.run([sys.executable,'-B','static3d.py',*map(str,args)],check=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(task,[(2,0,24),(2,1,24),(4,0,24),(4,1,24),(4,0,40),(4,1,40),(1,0,24),(1,1,24)]))
