"""Show the actual KiCad centre lines, overlaid in component-side coordinates."""
import os,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle
os.chdir(Path(__file__).resolve().parents[1])
g=json.loads(Path('pcb/geometry.json').read_text())
fig,axs=plt.subplots(1,2,figsize=(14,7),layout='constrained')
for ax,layer,title,colors in zip(axs,['In3.Cu','B.Cu'],['L4    /    In3.Cu','L6    /    B.Cu'],[('#903910','#dc7b32'),('#045069','#159e9a')]):
    ax.set_aspect('equal');ax.set_facecolor('#f5f7fa')
    ax.add_patch(Rectangle((37.5,25.5),15,15,color='#dce4ed'))
    for i in range(14):
        for j in range(14):ax.add_patch(Circle((38.5+i,26.5+j),.2,color='#a3b2c1',lw=0))
    for i in range(68):ax.add_patch(Circle((65.955-i//2*1.27,61.69+i%2*3.81+(i//2)%2*1.905),.65,color='#cdd6df',lw=0))
    for n,parts in g.items():
        if parts[-1][0]!=layer:continue
        c=colors[n[-1]=='N']
        x,y=parts[-1][2]
        for la,a,b,w,l in parts:
            if la=='via':
                ax.add_patch(Circle(a,.20,color=c,linewidth=0,zorder=4));continue
            ax.plot(*zip(a,b),color=c,lw=w*7.7,solid_capstyle='round')
        ax.add_patch(Circle((x,y),.61,color=c,lw=0))
        ax.add_patch(Circle((x,y),.39,color='white',lw=0))
        if n[-1]=='P':ax.text(x+(-.4 if n=='CH16_P' else .4 if n=='CH15_P' else 0),69.5,str(int(n[2:4])),ha='center',fontsize=8,color='#234')
    ax.set_title(title+'    •    16 pairs',loc='left')
    ax.set_xlim(17,73);ax.set_ylim(71,23);ax.set_xlabel('PCB x (mm)   /   J1 channel index below pads')
    ax.set_ylabel('PCB y (mm)')
    for spine in ax.spines.values():spine.set_color('#cdd6df')
fig.suptitle('SG32     /     U1 to J1     •     top view, including L1 escapes     •     dark P, light N',fontsize=15)
fig.savefig('pcb/lvds.png',dpi=185)
fig.savefig('pcb/lvds.pdf')

