"""Produce all derived results after running batch.py and extra.py in this directory."""
import sys,subprocess,os
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
for script in ['analyze','equal_time','sensitivity','viewer','plot','matrix']:
    python=sys.argv[1] if len(sys.argv)>1 and script in ('matrix','plot') else sys.executable
    subprocess.run([python,script+'.py'],check=True)
