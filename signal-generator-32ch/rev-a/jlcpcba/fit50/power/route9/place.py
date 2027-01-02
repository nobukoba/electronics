import shapely as s, numpy as np,json,math
from pathlib import Path
t,p,v=json.load(open('../route8/sg32.json'))
obs=[s.LineString([a,b]).buffer(w/2+.423) for n,l,a,b,w in t]+[s.Polygon(g).buffer(.49) for n,r,a,g in p]+[s.Point(h).buffer(.75) for n,h,*_ in v]+[s.Point(x,y).buffer(3.6) for x in [4,71] for y in [4,46]]
tree=s.STRtree(obs)
via=np.array([q for n,q,*_ in v if n.startswith('/CH')])
ground=[q for n,q,*_ in v if n=='/GND']+[np.mean(np.array(g).T,axis=1).tolist() for n,r,a,g in p if not a and n=='/GND']
d=lambda a,b:np.linalg.norm(np.array(a)[:,None]-b,axis=2)
cand=np.array([(i/10,j/10) for i in range(130,740) for j in range(100,490)])
cand=np.delete(cand,np.unique(tree.query(s.points(cand),predicate='intersects')[0]),axis=0)
added=[]
dist=d(via,ground).min(axis=1)
for index in np.argsort(-dist):
 q=via[index]
 prev=np.min(np.linalg.norm(ground-q,axis=1))
 if prev<1.55:continue
 a=cand[np.linalg.norm(cand-q,axis=1)<min(prev-.25,3.5)]
 if len(a)==0:continue
 ds=d(a,via)
 score=np.linalg.norm(a-q,axis=1)-.18*np.maximum(0,2-ds[:,dist>1.55]).sum(axis=1)
 h=a[score.argmin()]
 added.append(h.tolist());ground.append(h.tolist())
 cand=cand[np.linalg.norm(cand-h,axis=1)>1.05]
print(len(added),np.percentile(dist,[50,95,100]),np.percentile(d(via,ground).min(axis=1),[50,95,100]))
json.dump(added,open('added.json','w'))
json.dump([t,p,v+[['/GND',h,.255,.15] for h in added]],open('sg32.json','w'))
