"""Estimate DC supply drop on routed centrelines with equal currents per load pad.
No GND, thermal, connector or regulator effects. Overlapping sections use max width.
All lengths in mm. The trace graph follows the generated 50 um routing grid.
"""
from pathlib import Path
import json,math,csv
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
def read(n):return json.loads((root/'design'/f'{n}.json').read_text())
base=read('copper')
def calc(net,source,target,tracks,sense=None):
    ids={}
    def node(x,y,z=0):return ids.setdefault((round(x*20),round(y*20),z),len(ids))
    edges={}
    def edge(a,b,r):
        pair=tuple(sorted([a,b]))
        if a!=b:edges[pair]=min(edges.get(pair,1e9),r)
    rho=1.724e-5
    for n,x,y,u,v,z,w in tracks:
        if n!=net:continue
        if z=='via':
            # 0.20 mm finished via, assumed 20 um plated wall.
            for a,b,h in [(0,2,.84),(2,1,.76)]:
                edge(node(x,y,a),node(x,y,b),rho*h/(math.pi*.22*.02))
            continue
        length=math.hypot(u-x,v-y)
        count=round(max(abs(u-x),abs(v-y))*20)
        r=rho*length/(count*2*w*(.0152 if z==2 else .035))
        a=node(x,y,z)
        for k in range(1,count+1):
            b=node(x+(u-x)*k/count,y+(v-y)*k/count,z)
            edge(a,b,r)
            a=b
    src=[];loads=[]
    for ref,pin,n,x,y,u,v,t in base['pads']:
        if n!=net or ref not in (source,target):continue
        if sense and net=='2V5' and pin in ('M7','N7'):continue  # strap inputs
        idx=node(x,y)
        if ref==source:src.append(idx)
        else:loads.append((idx,pin))
        if ref=='J3':
            for z in (1,2):edge(idx,node(x,y,z),1e-5)
    assert len(src)==1 and loads
    if sense:
        tap,=[node(x,y) for ref,pin,n,x,y,*_ in base['pads'] if n==net and ref==sense]
    i=[];j=[];values=[]
    for (a,b),r in edges.items():
        i.extend([a,b,a,b]);j.extend([a,b,b,a]);values.extend([1/r,1/r,-1/r,-1/r])
    keep=np.arange(len(ids))!=src[0]
    M=coo_matrix((values,(i,j)),shape=(len(ids),)*2).tocsr()[keep][:,keep]
    I=np.zeros(len(ids));V=I.copy()
    for a,pin in loads:I[a]+=1/len(loads)
    V[keep]=spsolve(M,I[keep])
    assert np.all(np.isfinite(V))
    if sense:
        return {pin:float((V[a]-V[tap])*1000) for a,pin in loads}
    drop,pin=max((V[a]*1e3,pin) for a,pin in loads)
    return [net,source,target,len(loads),pin,round(drop,3),round(drop*.25,3),round(drop*.5,3)]
if __name__=='__main__':
    with (root/'pcb/drop.csv').open('w',newline='') as fp:
        writer=csv.writer(fp)
        writer.writerow('net source target pads worst_pin mOhm_equal_load mV_at_250mA mV_at_500mA'.split())
        for n,s,t in [('1V0','L1','U1'),('1V8','L2','U1'),('2V5','L3','U1'),('USB3V3','U10','U2')]:
            row=calc(n,s,t,read('rails'));print(row);writer.writerow(row)
