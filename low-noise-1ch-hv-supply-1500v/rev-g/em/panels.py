"""Plot only solver data embedded in fields.html. Slice z=16 mm."""
from pathlib import Path
import re,base64,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).parent
html=(p/'fields.html').read_text(encoding='utf8')
d=json.loads(re.search(r'const raw=(.*?), heights=',html).group(1))
matplotlib.rcParams.update({'svg.fonttype':'none','font.family':'DejaVu Sans','svg.hashsalt':'hv01'})
fig,axs=plt.subplots(2,3,figsize=(12.8,7.7),layout='constrained')
fig.set_facecolor('#f5f8fa')
for col,(key,title) in enumerate([('DC','Static E   /   V per mm'),('E100','E   /   100 MHz   •   dB'),('H100','H   /   100 MHz   •   dB')]):
    q=np.frombuffer(base64.b64decode(d[key]),dtype=np.uint8).reshape(2,6,61,81)/255.
    for g in (0,1):
        ax=axs[g,col];a=q[g,2]
        if not g:ax.set_title(title,fontweight='bold',fontsize=12,pad=10,color='#132c46')
        m=ax.imshow(a*600 if not col else a*90-90,cmap='inferno' if not col else 'viridis',vmin=0 if not col else -90,vmax=600 if not col else 0,extent=(-1,161,-1,121),origin='lower',interpolation='nearest')
        ax.set_xticks([0,40,80,120,160]);ax.set_yticks([0,30,60,90,120]);ax.tick_params(labelsize=8)
        if not col:ax.set_ylabel('Grounded screen' if g else 'No screen',fontweight='bold',color='#00695c')
        if g:ax.axvline(108,52/122,112/122,color='white',linestyle='--',linewidth=1)
    fig.colorbar(m,ax=axs[:,col],orientation='horizontal',aspect=35,pad=.04).ax.tick_params(labelsize=8)
fig.suptitle('HV 01    /    HORIZONTAL FIELD SLICES    •    z = 16 mm    /    XY in mm',fontweight='bold',fontsize=15,color='#132c46')
fig.savefig(p/'panels.svg',metadata={'Date':None})
(p.parents[1]/'.local'/'previews').mkdir(parents=True,exist_ok=True)
fig.savefig(p.parents[1]/'.local'/'previews'/'gfield.png',dpi=68)

