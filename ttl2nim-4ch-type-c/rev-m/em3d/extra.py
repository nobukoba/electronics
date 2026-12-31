"""Sensitivity runs: unchanged model with longer record and lower case conductivity."""
from pathlib import Path
import subprocess,sys,os,concurrent.futures
root=Path.cwd().resolve()
def job(mode,src):
    model=(root/'model.py').read_text(encoding='utf-8-sig')
    model=model.replace('name=mode+str(source)',"name='"+mode+"'+str(source)")
    if mode=='lowerloss':
        model=model.replace("'resin',epsilon=3,kappa=.015","'resin',epsilon=3,kappa=.0015")
    assert mode in ['extended','lowerloss']
    target=root/(mode+'.py')
    target.write_text(model,encoding='utf8')
    env=dict(os.environ,THREADS='2',STEPS='165000' if mode=='extended' else '85000')
    with open(mode+str(src)+'.log','w') as out:
        subprocess.run([sys.executable,str(target),'full',str(src)],env=env,stdout=out,stderr=subprocess.STDOUT,check=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        jobs=[ex.submit(job,m,k) for m,k in [('lowerloss',3),('extended',5)]]
        for j in jobs:j.result()
