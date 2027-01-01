from pathlib import Path
import csv,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
p=Path(__file__).resolve().parent
s=list(csv.DictReader((p/'edge.csv').open()))
m=np.array([int(r['valley_below_minus100_count']) for r in s]).reshape(8,11)
fig,ax=plt.subplots(figsize=(9.5,5))
ax.imshow(m,aspect='auto',cmap=LinearSegmentedColormap.from_list('channels',['#912e23','#ffe8b3','#08716e']),vmin=0,vmax=32)
for (j,i),n in np.ndenumerate(m):
    ax.text(i,j,str(n),ha='center',va='center',color='white' if n<6 or n>26 else '#192633')
ax.set_xticks(range(11),range(0,251,25));ax.set_yticks(range(8),range(300,651,50))
ax.set_xlabel('Second rising edge advance (ps)')
ax.set_ylabel('20–80% transition time (ps)')
ax.set_title('SG32    /    1 ns setting, heavy load    •    Channels reaching below −100 mV out of 32',pad=14)
fig.tight_layout();fig.savefig(p/'gap.png',dpi=145)
