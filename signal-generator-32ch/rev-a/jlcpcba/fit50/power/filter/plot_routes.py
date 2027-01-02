import json
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Circle
from matplotlib.lines import Line2D
nets={'/RAW5':'#d66d20','/SOFT5':'#cd4e26','/EXT5':'#c14a48','/1V0':'#036aa5','/1V8':'#147d66','/2V5':'#8148ac','/GND':'#53677a'}
fig,axes=plt.subplots(2,1,figsize=(13,8.5))
for ax,file,title in zip(axes,['before','sg32'],['Before   /   supply and sense routing','Revised   /   sense returns to output capacitor vias']):
 t,pads,vias=json.load(open(file+'.json'))
 ax.set(xlim=(0,64),ylim=(40.5,11.5),aspect='equal')
 ax.set_title(title,loc='left',weight='bold')
 ax.axis('off')
 for n,r,s,g in pads:
  if n in nets:ax.fill(*zip(*g),color='#d7e1eb',lw=0)
 for n,l,a,b,w in t:
  if l not in ['In3.Cu','B.Cu']:continue
  ax.plot(*zip(a,b),solid_capstyle='round',lw=w*12,color=nets.get(n,'#748292'))
 for n,(x,y),w,h in vias:
  ax.add_patch(Circle((x,y),w,fc='white',ec=nets.get(n,'#748292'),lw=1.2,zorder=3))
 for x,y,name in [(12.72,20.95,'C9'),(12.2,31.56,'C11'),(7.65,38.85,'C13'),(43.575,28,'C62'),(43.575,22,'C60'),(58.225,35.55,'C61'),(51.425,35.45,'C59')]:
  ax.text(x-1.1,y-1.05,name,ha='right',fontsize=9,weight='bold',color='#172939')
fig.legend(handles=[Line2D([],[],color=nets[n],lw=4,label=n[1:]) for n in ['/EXT5','/1V0','/1V8','/2V5']],loc='lower center',ncol=4,frameon=False)
fig.subplots_adjust(.015,.06,.985,.94,hspace=.2)
fig.savefig('routing.png',dpi=130,bbox_inches='tight')
