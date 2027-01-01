from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess,sys
def run(p):
    subprocess.run([sys.executable,str(Path(__file__).with_name('circuit.py')),*p],check=True)
with ThreadPoolExecutor(2) as pool:
    list(pool.map(run,[(c,m) for m in ('all','even') for c in ('base','heavy','short_eye')]))
