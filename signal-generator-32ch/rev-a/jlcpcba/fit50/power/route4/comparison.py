import numpy as np,json
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
fig=plt.figure(figsize=(12,7),layout='constrained')
grid=fig.add_gridspec(2,3,height_ratios=[1.7,1])
colors=['#0d7294','#9356ae','#d67524']
axb=fig.add_subplot(grid[1,:])
for col,root in enumerate(['../route3/','']):
 g=json.load(open(root+'geometry.json'))
 ax=fig.add_subplot(grid[0,col])
 rate=np.loadtxt(root+'parallel.csv',delimiter=',',skiprows=1)[:,3]
 for pn in 'PN':
  p=g['/CH09_'+pn]
  for a,b in zip(p,p[1:]):
   if a[2]!=b[2]:ax.scatter(*a[:2],s=25,color='white',edgecolor='#283849',zorder=4)
   else:ax.plot([a[0],b[0]],[a[1],b[1]],color=colors[a[2]],lw=1.6,ls='-' if pn=='P' else '--')
  ax.text(p[-1][0]-1.4,p[-1][1]+.25,pn)
 ax.set(aspect='equal',xlim=(42,66),ylim=(47,22),title=f'CH09    /    ROUTE{3+col}    /    {rate[9]:.1f}%')
 ax.grid(alpha=.14)
 axb.bar(np.arange(32)+.38*(col-.5),rate,.38,color=['#aabac5','#0d7294'][col],label=f'ROUTE{3+col}')
axb.set(xticks=np.arange(32),ylabel='Parallel length (%)',xlabel='Channel',xlim=(-.6,31.6),ylim=(0,105))
axb.legend(ncol=2,loc='upper center',frameon=False)
ax=fig.add_subplot(grid[0,2]);ax.axis('off')
ax.legend(handles=[Line2D([0],[0],color=c,label=l,lw=2) for c,l in zip(colors,['F.Cu','In3.Cu','B.Cu'])]+[Line2D([0],[0],color='#283849',ls=s,label=l) for s,l in [('-','P'),('--','N')]]+[Line2D([0],[0],marker='o',markerfacecolor='white',color='#283849',ls='',label='Via')],loc='center left',frameon=False,fontsize=12)
fig.suptitle('SG32    /    CH09 routing in mm and parallel length by channel',fontsize=16)
fig.savefig('comparison.png',dpi=160)
