"""Route each BGA edge to the paired lanes with negotiated congestion."""
from pathlib import Path
import csv, json, heapq, math, os
os.chdir(Path(__file__).resolve().parents[1])
pins=list(csv.DictReader(open('../spartan7/pinout.csv')))
dirs=[(a,b,math.hypot(a,b)) for a in (-1,0,1) for b in (-1,0,1) if a or b]
def around(r):
    return [(x,y) for x in range(-r,r+1) for y in range(-r,r+1) if x*x+y*y<r*r]
def expand(points,offs):return {(x+i,y+j) for x,y in points for i,j in offs}
def turn(path):
    return [p for i,p in enumerate(path) if i==0 or i==len(path)-1 or (path[i-1][0]+path[i+1][0],path[i-1][1]+path[i+1][1])!=(2*p[0],2*p[1])]
def calc(sign,layer):
    vias={};ends={}
    for i in range(16):
        ch=i if sign==1 else 31-i
        for p in 'PN':
            key=f'CH{ch:02}_{p}'
            ball=pins[ch][p]
            x=int((sign*(int(ball[1:])-7.5)+.5)*10)
            y=260+10*'ABCDEFGHJKLMNP'.index(ball[0])
            if key in ('CH30_P','CH28_N','CH29_P'):y+=10
            vias[key]=(x,y)
            if i%2==layer:
                ends[key]=(85,255+10*i+(2 if p=='P' else -2))
    assert len(set(vias.values()))==32
    history={};paths={};zones={}
    for it in range(60):
        for k in (list(ends) if it%2==0 else list(ends)[::-1]):
            if it and k not in bad:continue
            start=vias[k];end=ends[k]
            blocked=expand(set(vias.values())-{start},[(x,y) for x,y in around(4) if x*x+y*y<16])
            occupied=set().union(*(z for t,z in zones.items() if t!=k))
            todo=[(0,0,start,(0,0))];cost={start:0};prev={}
            while todo:
                _,g,v,last=heapq.heappop(todo)
                if g!=cost[v]:continue
                if v==end:break
                for a,b,d in dirs:
                    pt=x,y=v[0]+a,v[1]+b
                    if x>82 and y!=end[1]:continue
                    if x<7 or x>85 or y<228 or y>430 or pt in blocked:continue
                    h=g+d+(0 if last==(a,b) else 1.6)+history.get(pt,0)+((3+it*1.4) if pt in occupied else 0)
                    if h<cost.get(pt,1e8):
                        cost[pt]=h;prev[pt]=v
                        heapq.heappush(todo,(h+math.hypot(85-x,end[1]-y),h,pt,(a,b)))
            route=[end]
            while route[-1]!=start:route.append(prev[route[-1]])
            paths[k]=route[::-1];zones[k]=expand(route,around(2))
        bad=set()
        for k,path in paths.items():
            for j in paths:
                if j==k:continue
                hits=set(path)&zones[j]
                if hits:
                    bad.update([j,k])
                    for p in hits:history[p]=history.get(p,0)+4
        if not bad:break
    print(sign,layer,it,bad,flush=True)
    assert not bad
    return {k:turn(v) for k,v in paths.items()}
out={}
for sign in [1,-1]:
    for layer in range(2):out.update(calc(sign,layer))
Path('design/escape.json').write_text(json.dumps(out,indent=1))







