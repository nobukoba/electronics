"""Render nominal supply centre lines and plated vias, component-side view."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
root=Path(__file__).resolve().parents[1]
load=lambda n:json.loads((root/'design'/f'{n}.json').read_text())
obj=load('copper')
routes=obj['tracks']+load('rails')
colors={'1V0':'#a93224','1V8':'#23649e','2V5':'#05745a','EXT5':'#852b82','USB3V3':'#ad5700','VBUS':'#16314d','FT1V8':'#495d2b','VPHY':'#745829','VPLL':'#487180'}
fig,axs=plt.subplots(2,2,figsize=(15,11))
for ax,(name,z) in zip(axs.flat,[('All supply routes',None),('L1   /   F.Cu',0),('L4   /   In3.Cu',2),('L6   /   B.Cu',1)]):
    ax.set_aspect('equal');ax.set_xlim(0,90);ax.set_ylim(56,0)
    ax.set_facecolor('#f5f7fa');ax.tick_params(labelsize=8)
    ax.set_title(name,loc='left',weight='bold',color='#14334b')
    for r,p,n,x,y,w,h,t in obj['pads']:
        if y<56 and (z in (0,None) or r=='J3'):
            ax.add_patch(Rectangle((x-w,y-h),2*w,2*h,fc=colors.get(n,'#c3cbd5'),alpha=.52,lw=0))
    for supply in (False,True):
        seg=[a for a in routes if a[5]!='via' and (z is None or a[5]==z) and (a[0] in colors)==supply]
        ax.add_collection(LineCollection([[(x,y),(u,v)] for n,x,y,u,v,t,w in seg],colors=[colors.get(a[0],'#c1cbd1') for a in seg],linewidths=[max(.65,a[6]*9) if supply else .32 for a in seg],capstyle='round'))
    for n,c in colors.items():
        pts=[a[1:3] for a in routes if a[0]==n and a[5]=='via']
        if pts:ax.scatter(*zip(*pts),s=7,facecolor='white',edgecolor=c,lw=.75)
fig.suptitle('SG32    /    Rev A      •      Supply routing',x=.065,ha='left',size=18,weight='bold',color='#14334b')
for i,(n,c) in enumerate(colors.items()):fig.text(.065+.10*i,.926,n,color=c,weight='bold',size=12)
fig.text(.065,.035,'Board coordinates in mm    /    y = 0–56 mm    /    Supply vias shown as rings    /    Ground planes on L2, L3 and L5 omitted    /    Draft')
fig.subplots_adjust(left=.06,right=.98,top=.875,bottom=.095,hspace=.21,wspace=.1)
fig.savefig(root/'pcb/power.pdf');fig.savefig(root/'pcb/power.png',dpi=135)
