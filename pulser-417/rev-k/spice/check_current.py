import sys,os,tempfile,subprocess,shutil
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import deck,models
for b in (2.7,3,3.2):
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)
  for k in ('132','38'):
   shutil.copy(models/('SN74LVC1G'+k+'.cir'),p)
  net=deck((180,120,10,3.9,22,330,1),b,step=5).replace("XU3 drv","Vs drv d 0\nXU3 d").replace("v(diff) v(clk) v(inv) v(drv)","i(Vs) v(drv) v(vp)")
  (p/'run.cir').write_text(net)
  (p/'.spiceinit').write_text('set ngbehavior=ps\n')
  subprocess.run([os.environ['NGSPICE'],'-b','-o','run.log','run.cir'],cwd=p,check=True,stdout=subprocess.DEVNULL)
  t,i,d,v=np.loadtxt(p/'samples.tsv').T[[0,1,3,5]]
  assert t[-1]>57e-9
  print('Vbat V, peak mA, time over 50mA ns:',b,i.max()*1000,np.sum(np.diff(t)*(i[1:]>.05))*1e9)
