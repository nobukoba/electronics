import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt,json
from matplotlib.patches import Polygon,Rectangle
from matplotlib.font_manager import FontProperties
font=FontProperties(fname='C:/Windows/Fonts/meiryo.ttc')
fig,axes=plt.subplots(1,2,figsize=(13,6))
for ax,dx in zip(axes,[0,4]):
 ax.set(xlim=(-1,76),ylim=(57,-10),aspect='equal')
 ax.axis('off')
 ax.add_patch(Rectangle((0,0),75,50,fc='#eef4f6',ec='#142f49',lw=1.5))
 for n,polys in json.load(open('courtyards-right%d.json'%dx)).items():
  for poly in polys:
   x,y=zip(*poly);X=(min(x)+max(x))/2;Y=(min(y)+max(y))/2
   col='#006b65' if n=='U1' else '#233f60' if n.startswith(('U','J','Y')) else '#c45a26' if n.startswith('TP') else '#8798a6'
   ax.add_patch(Polygon(poly,fc=col,ec='white',lw=.45))
   tag={'U1':'Spartan-7','U2':'FT2232H','J1':'KEL 68    /    OUTPUT','J2':'USB-C','J3':'DC','U3':'Flash','Y1':'OSC'}.get(n,n)
   if n[0] in 'JULYH':ax.text(X,Y,tag,ha='center',va='center',color='white',fontsize=9 if n in ['U1','U2','J1','J2','J3'] else 6,weight='bold')
 ax.plot([0,75],[50,50],ls='--',lw=1,color='#28b2ae')
 ax.text(0,-7,'B    FPGAと発振器をさらに右へ4 mm' if dx else 'A    FPGAの位置を維持して試験点を右下へ',fontproperties=font,fontsize=14,color='#233f60')
 ax.text(75,-2,'FPGA   X = %d mm     /     75 × 50 mm'%(51+dx),ha='right',fontsize=10,color='#006b65')
plt.tight_layout(pad=.55);plt.savefig('right.png',dpi=115)
