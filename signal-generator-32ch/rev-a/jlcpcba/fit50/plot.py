import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt,json
from matplotlib.patches import Polygon,Rectangle
fig,ax=plt.subplots(figsize=(10,8))
ax.set(xlim=(-2,77),ylim=(58,-5),aspect='equal')
ax.axis('off')
ax.add_patch(Rectangle((0,0),75,50,fc='#eef4f6',ec='#142f49',lw=2))
for n,polys in json.load(open('courtyards.json')).items():
 for poly in polys:
  x,y=zip(*poly);X=(min(x)+max(x))/2;Y=(min(y)+max(y))/2
  col='#006b65' if n=='U1' else '#233f60' if n.startswith(('U','J','Y')) else '#c45a26' if n.startswith('L') else '#8798a6'
  if n in ('U4','U5','U6','U11'):col='#c45a26'
  ax.add_patch(Polygon(poly,fc=col,ec='white',lw=.65))
  tag={'U1':'Spartan-7','U2':'FT2232H','J1':'KEL 68    /    OUTPUT','J2':'USB-C','J3':'DC','U3':'Flash'}.get(n,n)
  if n[0] in 'JULYH':ax.text(X,Y,tag,ha='center',va='center',color='white',fontsize=11 if n in ['U1','U2','J1','J2','J3'] else 8,weight='bold')
ax.plot([0,75],[50,50],ls='--',lw=1,color='#28b2ae')
ax.text(75,-2,'SG32    /    75 × 50 mm     •     Placement study, unrouted',ha='right',fontsize=13,weight='bold',color='#233f60')
plt.tight_layout(pad=.2);plt.savefig('layout.png',dpi=135)
