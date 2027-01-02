import subprocess,sys
for name in ('build','check'):
 with open(name+'.log','w') as f:subprocess.run([sys.executable,'-u',name+'.py'],check=True,stdout=f)
