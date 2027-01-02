import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt,json
fig,ax=plt.subplots(figsize=(5,6),facecolor='#0c5345')
ax.axis('off');ax.set(aspect='equal',xlim=(-148.5,-126.5),ylim=(-93,-66.6))
for poly in json.load(open('preview.json')):
 for i,p in enumerate(poly):ax.fill(*zip(*p),color='#0c5345' if i else 'white',lw=0)
fig.subplots_adjust(0,0,1,1)
plt.savefig('rear-silk.png',dpi=115)

fig,axes=plt.subplots(1,2,figsize=(9,4.8),facecolor='#0c5345')
for ax,polys in zip(axes,json.load(open('comparison.json'))):
 ax.axis('off');ax.set(aspect='equal',xlim=(-8,8),ylim=(8.5,-8.5))
 for poly in polys:
  for i,p in enumerate(poly):ax.fill(*zip(*p),color='#0c5345' if i else 'white',lw=0)
fig.subplots_adjust(0,0,1,1,wspace=0)
plt.savefig('official-vs-gerber.png',dpi=100)
