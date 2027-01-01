"""Connect remaining top-side GND pads to nearby filled GND layers."""
from bridge import *
for f in ('base','control'):objs['tracks']+=json.loads(Path('design/'+f+'.json').read_text())
block=masks('GND',(0,0),(0,0))
goals=set();routed=set()
for n,x,y,u,v,t,w in objs['tracks']:
    if n=='GND':
        goals.add((round(10*x),round(10*y)))
        if t==0:routed.add((round(10*x),round(10*y)))
def attach(a):
    if a in goals:return True
    prev={};cost={a:0};h=[(0,a,None)]
    while h:
        g,p,d=heapq.heappop(h)
        if cost[p]!=g:continue
        if g>49:return False
        if not block[2,p[0],p[1]] or p in goals:break
        for dx,dy,l in dirs:
            i,j=p[0]+dx,p[1]+dy
            if block[0,i,j]:continue
            v=g+l+(0 if d in [None,(dx,dy)] else 1.8)
            if v<cost.get((i,j),1e8):
                cost[i,j]=v;prev[i,j]=p;heapq.heappush(h,(v,(i,j),(dx,dy)))
    else:return False
    if p not in goals:
        i,j=p;out.append(['GND',i/10,j/10,i/10,j/10,'via',.2])
        block[2,i-6:i+7,j-6:j+7]=True
    path=[p]
    while path[-1]!=a:path.append(prev[path[-1]])
    goals.update(path)
    nodes=[p for i,p in enumerate(path) if i==0 or i==len(path)-1 or any(path[i-1][j]+path[i+1][j]!=2*p[j] for j in [0,1])]
    for (x,y),(u,v) in zip(nodes,nodes[1:]):out.append(['GND',x/10,y/10,u/10,v/10,0,.05])
    return True
for r,p,n,x,y,*_ in objs['pads']:
    if n!='GND' or r in ('J1','J3') or p=='SH':continue
    if not attach((round(x*10),round(y*10))):print('open',r,p)
print('added',len(out))
Path('design/returns.json').write_text(json.dumps(out))

