"""Local signal routing on F/B in the configuration area, grid 0.1 mm."""
import heapq,json,math,os
from pathlib import Path
import numpy as np
os.chdir(Path(__file__).resolve().parents[1])
objs=json.loads(Path('design/copper.json').read_text())
pads={(r,p):(round(x*10),round(y*10),0,n) for r,p,n,x,y,_,_,_ in objs['pads']}
def point(r,p):return pads[r,str(p)]
todo=[]
def connect(r,p,s,q):
    a=point(r,p);b=point(s,q)
    assert a[3]==b[3] and a[3] not in ('','GND','USB3V3','2V5')
    todo.append((a[3],a[:3],b[:3]))
for p,q in [(4,2),(3,1)]:connect('U7',p,'R27',q)
for r,p,t,q in [('U7',1,'R29',1),('U7',2,'R30',1),('R27',1,'R28',1)]:connect(r,p,t,q)
for p,q in [(63,1),(62,2),(61,3)]:connect('U2',p,'U7',q)
for p,q in [('B12',2),('B11',5),('C11',1),('C10',7),('D10',3),('A8',6)]:connect('U1',p,'U3',q)
for p,r in [(1,7),(3,8),(7,9)]:connect('U3',p,'R'+str(r),2)
connect('U1','B10','R10',2)
for p,q in [(2,1),(3,3)]:connect('U2',p,'Y2',q)
for p,c in [(1,42),(3,43)]:connect('Y2',p,'C'+str(c),1)
connect('U2',6,'R3',1)
connect('U2',14,'R4',1)
for p,r,q in [(16,'U8',4),(17,'U8',5),(18,'U9',4),(19,'U8',6),(38,'U8',7),(39,'U9',5)]:connect('U2',p,r,q)
connect('U8',13,'R31',1)
connect('U2',60,'R5',1);connect('R5',1,'R32',1)
for r,p,s,q in [('U8',14,'U8',15),('R33',1,'R32',2),('U8',14,'R33',1),('U9',15,'R32',2)]:connect(r,p,s,q)
for pin,ref,p in [('M5','U8',10),('M4','U9',12),('A7','R31',2),('M6','U8',11),('P7','U8',12),('P6','U9',13)]:connect('U1',pin,ref,p)
special={n for n,a,b in todo}
Path('design/signal_classes.json').write_text(json.dumps(sorted(special)))
extra=set()
out=[]
# Local coordinates in tenths of a mm.
def masks(net,a,b,back=1):
    lo=max(20 if net in extra else 130,min(a[0],b[0])-94);hi=min(890 if net in extra else 700,max(a[0],b[0])+66)
    ly=max(24,min(a[1],b[1])-60);hy=min(515,max(a[1],b[1])+65)
    block=np.ones((3,910,730),dtype=bool)
    if net=='GND':lo,hi,ly,hy=10,890,10,510
    block[:,lo:hi,ly:hy]=False
    def item(n,x,y,u,v,t,w):
        if t=='rect' or t=='circle':
            x1,x2=x-u,x+u;y1,y2=y-v,y+v
        else:
            x1,x2=min(x,u)-w,max(x,u)+w;y1,y2=min(y,v)-w,max(y,v)+w
        if x1>hi/10+1 or x2<lo/10-1 or y1>hy/10+1 or y2<ly/10-1:return
        ax=max(0,int(x1*10)-6);bx=int(x2*10)+7;ay=max(0,int(y1*10)-6);by=int(y2*10)+7
        X,Y=np.ogrid[ax:bx,ay:by];X=X*.1;Y=Y*.1
        if t=='rect':d=np.hypot(np.maximum(abs(X-x)-u,0),np.maximum(abs(Y-y)-v,0))
        elif t=='circle':d=np.hypot(X-x,Y-y)-u
        else:
            f=np.clip(((X-x)*(u-x)+(Y-y)*(v-y))/max((u-x)**2+(v-y)**2,1e-9),0,1)
            d=np.hypot(X-x-f*(u-x),Y-y-f*(v-y))-w
        z=block[:,ax:bx,ay:by]
        fine=net!='GND' and (n in special or n in extra or n.startswith('CH'))
        z[2]|=d<(.31 if net==n=='GND' and t in ('rect','circle') else .36 if fine else .41)
        if n==net:return
        if t in ('via','rect','circle',0):z[0]|=d<(.255 if net=='GND' else .181 if fine else .255)
        if t in ('via',back) or (x<35 and y<8 and t in ('rect','circle')):z[1]|=d<(.181 if fine else .255)
    for r,p,n,x,y,u,v,t in objs['pads']:item(n,x,y,u,v,t,0)
    for args in objs['tracks']:item(*args)
    return block
dirs=[(dx,dy,math.hypot(dx,dy)) for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy]
def solve(n,a,b,back=1):
    block=masks(n,a,b,back)
    heap=[(0,0,a,None)];prev={};cost={a:0}
    while heap:
        _,g,pos,d0=heapq.heappop(heap)
        if cost[pos]!=g:continue
        if pos==b:break
        x,y,z=pos
        for dx,dy,ds in dirs+([(0,0,40)] if not block[2,x,y] else []):
            t=1-z if not dx and not dy else z
            pt=i,j,k=x+dx,y+dy,t
            if block[k,i,j]:continue
            h=g+ds+(0 if d0==(dx,dy) else 2.6)+.16*k
            if h<cost.get(pt,1e9):
                prev[pt]=pos;cost[pt]=h
                heapq.heappush(heap,(h+1.25*math.hypot(i-b[0],j-b[1])+22*k,h,pt,(dx,dy)))
    if b not in prev:return
    path=[b]
    while path[-1]!=a:path.append(prev[path[-1]])
    path=path[::-1]
    way=[p for i,p in enumerate(path) if i==0 or i==len(path)-1 or any(path[i-1][j]+path[i+1][j]!=2*p[j] for j in range(3))]
    for (x,y,z),(u,v,t) in zip(way,way[1:]):
        obj=[n,x/10,y/10,u/10,v/10,(back if z else 0) if t==z else 'via',.05 if t==z else .2]
        out.append(obj);objs['tracks'].append(obj)
    return True
def original():
    import random
    order=6
    if order:random.Random(order).shuffle(todo)
    rank=['PUDC_B','D01','D00','FCS_B','D03','D02','CCLK']
    todo.sort(key=lambda r:rank.index(r[0]) if r[0] in rank else 8)
    for a,b,c,d in [('R16',1,'R31',2),('R18',1,'U8',12),('TP3',1,'R31',2),('TP4',1,'U8',11),('TP5',1,'U8',12),('TP6',1,'U9',13),('R34',1,'U8',10),('R35',1,'U9',12),('R17',1,'TP4',1)]:connect(a,b,c,d)
    missing=[]
    for n,a,b in todo:
        if not solve(n,a,b):
            candidates=sorted({(round(x*10),round(y*10),0) for net,x,y,u,v,z,w in out if z==0 and net==n and math.dist((10*x,10*y),a[:2])>5},key=lambda p:math.dist(a,p))
            if n not in ['UART_TO_FPGA','UART_FROM_FPGA','TMS','TCK','TDI','TDO'] or not candidates or not any(solve(n,a,p) for p in candidates[:8]):missing.append((n,a,b))
    print(order,len(missing),missing,len(out),flush=True)
    Path('design/bridge.json').write_text(json.dumps(out))
    
    
    
    
    
    
    
    
    
    
    
    

if __name__=='__main__':original()




