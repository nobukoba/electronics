"""Supplemental fixed-duration record. Compare the four cases at matched times."""
import os,sys,subprocess
with open('fineloss5.log','w') as fp:
    subprocess.run([sys.executable,'-u','model.py','fineloss','5'],env=dict(os.environ,STEPS='64000',THREADS='1'),stdout=fp,stderr=subprocess.STDOUT,check=True)
