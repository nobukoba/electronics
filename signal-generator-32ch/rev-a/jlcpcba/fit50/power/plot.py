import matplotlib
matplotlib.use('Agg')
from matplotlib.patches import Polygon,Rectangle
import matplotlib.pyplot as plt,json
polys,lines=json.load(open('geometry.json'))
fig,ax=plt.subplots(figsize=(12,9.4))
ax.set(xlim=(-1,76),ylim=(57,-6),aspect='equal')
ax.axis('off')
ax.add_patch(Rectangle((0,0),75,50,fc='#f1f5f9',ec='#213451',lw=1.7))
highlight='U4 U5 U6 U11 L1 L2 L3 L4 C8 C9 C10 C11 C12 C13 R36 C75 C76 C72'.split()
for n,ps in polys.items():
 for poly in ps:
  x,y=zip(*poly);X=(min(x)+max(x))/2;Y=(min(y)+max(y))/2
  col='#08766a' if n in ['C59','C60','C61','C62'] else '#aa501c' if n in highlight else '#2c4363' if n in ['U1','U2','J1','J2','J3'] else '#c9d3df'
  ax.add_patch(Polygon(poly,fc=col,ec='white',lw=.7))
  if col!='#c9d3df':
   tag={'U1':'Spartan-7','U2':'FT2232H','J1':'KEL 68','J2':'USB-C','J3':'DC'}.get(n,n)
   ax.text(X,Y,tag,ha='center',va='center',color='white',fontsize=11 if n in ['U1','U2','J1','J2','J3'] else 8,weight='bold',rotation=90 if n in ['C75','C76','C72','R36'] else 0,bbox=dict(fc=col,pad=.3,ec='none'))
colors={'/1V0':'#a22a77','/1V8':'#285fc9','/2V5':'#08b89a','/EXT5':'#e58524'}
for n,u,v,w in lines:
 if n in colors:ax.plot(*zip(u,v),lw=1.2+w*1.9,c=colors[n],solid_capstyle='round')
for i,(n,c) in enumerate(colors.items()):ax.text(37+9*i,-2,n[1:],color=c,fontsize=12,weight='bold')
ax.text(0,-5,'SG32    /    75 × 50 mm     •     Partial power routing',fontsize=14,color='#213451',weight='bold')
plt.tight_layout(pad=.2);plt.savefig('power.png',dpi=115)
