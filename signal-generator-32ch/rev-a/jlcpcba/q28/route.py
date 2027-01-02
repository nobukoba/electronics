"""Local clearance optimization for SG32 Q28. Run pads.py with KiCad Python first."""
import json,re,math,collections,sys
from pathlib import Path
import numpy as np, shapely as sh
from scipy.optimize import minimize
size=.51
hole=.30
p=Path('../q27')
s=Path('seed.kicad_pcb').read_text(encoding='utf8')
pr=json.loads((p/'sg32.kicad_pro').read_text())
ns=pr['net_settings']
cl={x['name']:x['clearance'] for x in ns['classes']}
rules={x['pattern']:cl[x['netclass']] for x in ns['netclass_patterns']}
def clr(n):return rules.get(n,.1 if n.startswith('/CH') else .2)
xy=[]; weights=[];key={};parts=[];geo=[];records={};pads=json.load(open('pads.json'))
def point(n,x,y,w):
    i=key.get((n,x,y))
    if i is None:
        i=len(xy);xy.append([x,y]);weights.append(w);key[n,x,y]=i
    else:weights[i]=min(w,weights[i])
    return i
def add(i,j,r,n,l,kind):
    parts.append((i,j,r,n,l,kind))
    geo.append(sh.LineString([xy[i],xy[j]]) if i!=j else sh.Point(xy[i]))
pat=r'(?ms)^\t\((segment|via)\n.*?^\t\)$'
for m in re.finditer(pat,s):
    a=m[0];n=re.search(r'\(net "([^"]*)"',a)[1]
    v=m[1]=='via'
    r=size/2 if v else float(re.search(r'\(width ([\d.]+)',a)[1])/2
    l='*' if v else re.search(r'\(layer "([^"]+)',a)[1]
    ids=[]
    for x,y in re.findall(r'\((?:at|start|end) ([-\d.]+) ([-\d.]+)',a):
        x,y=float(x),float(y)
        w=1 if v else .26
        if not v and any(n==pn and (l=='F.Cu' or both) and left<=x<=right and top<=y<=bot for pn,left,top,right,bot,_,_,both in pads):w=0
        ids.append(point(n,x,y,w))
    records[m.start()]=ids
    add(ids[0],ids[-1],r,n,l,'v' if v else 't')
nt=len(parts)
for n,x,y,X,Y,circ,ref,both in pads:
    l='*' if both else 'F.Cu'
    if circ:
        i=point('pad'+ref,(x+X)/2,(y+Y)/2,0)
        add(i,i,(X-x)/2,n,l,'p')
    else:
        ids=[point('pad'+ref,a,b,0) for a,b in [(x,y),(X,y),(X,Y),(x,Y)]]
        for i,j in zip(ids,ids[1:]+ids[:1]):add(i,j,0,n,l,'p')
old=np.array(xy);W=np.array(weights)
def distance(x):
    v=x[K]-x[J];p=x[I]-x[J]
    t=np.clip((v*p).sum(1)/np.maximum(1.e-18,(v*v).sum(1)),0,1)
    diff=p-v*t[:,None]
    return (diff**2).sum(1)**.5,t,diff
A,B,CH,sign=np.array([(a,b,int(n[3:5]),1 if n.endswith('P') else -1) for a,b,r,n,l,t in parts if n.startswith('/CH') and t=='t']).T
def fun(z,pen):
    x=old.copy();x[active]+=z.reshape(-1,2)*scale
    d,t,f=distance(x);err=np.minimum(d-targets,0)
    g=f*(err*pen/np.maximum(d,1.e-12))[:,None]
    grad=np.zeros_like(x)
    for ix,vec in [(I,g),(J,(t-1)[:,None]*g),(K,-t[:,None]*g)]:
        for j in range(2):grad[:,j]+=np.bincount(ix,vec[:,j],minlength=len(x))
    delta=x[A]-x[B];length=(delta**2).sum(1)**.5
    skew=np.bincount(CH,sign*length,minlength=32)
    gradlength=delta*(pen*sign*skew[CH]/np.maximum(1.e-12,length))[:,None]
    for j in range(2):grad[:,j]+=np.bincount(A,gradlength[:,j],minlength=len(x))-np.bincount(B,gradlength[:,j],minlength=len(x))
    return .5*(z@z+pen*(err@err+skew@skew)),z+(grad[active]*scale).ravel()

original=old.copy()
source=(p/'sg32.kicad_pcb').read_text('utf8')
def byid(a):return re.search(r'\(uuid "([^"]+)"',a)[1]
orig={byid(m[0]):m[0] for m in re.finditer(pat,source)}
for m in re.finditer(pat,s):
 a=m[0];net=re.search(r'\(net "([^"]*)"',a)[1]
 if net.startswith('/CH') or (net=='/2V5' and ('B.Cu' in a or m[1]=='via')):
  for idx,v in zip(records[m.start()],re.findall(r'\((?:at|start|end) ([-\d.]+) ([-\d.]+)',orig[byid(a)])):
   original[idx]=list(map(float,v))
for (name,x,y),idx in key.items():
 if name=='padJ1':original[idx]+=[2.5,5]
goal=old.copy()
old=original.copy()
edges=np.array([(a,b) for a,b,*_ in parts],int)
W[(old[:,1]<97)&(old[:,0]<164)]=0
steps=14
for step in range(steps+1):
    old+=(goal-original)/steps if step else 0
    geo=sh.linestrings(old[edges])
    zero=edges[:,0]==edges[:,1]
    geo[zero]=sh.points(old[edges[zero,0]])
    near=sh.STRtree(geo).query(geo[:nt],predicate='dwithin',distance=1.8).T
    constraints=[]
    for h,k in near:
        if k<=h:continue
        a,b,r,n,l,t=parts[h];c,d,R,N,L,T=parts[k]
        if l!=L and '*' not in [l,L]:continue
        if n==N and (t,T)!=('v','p') and (t,T)!=('v','v'):continue
        gap=max(clr(n),clr(N))
        if t=='v' or T=='v':
            gap=max(gap,.146 if T=='p' or t==T else .126)
            if n==N:gap=.108 if T=='p' else .110
        if t==T=='t':gap=max(gap,.111)
        if n==N and T=='p' and (old[a,0]<125 or old[a,0]>155):gap=.110
        if n=='/CH26_N' and T=='p':gap=max(clr(n),clr(N),.136) if n!=N else .084
        target=gap+r+R
        dist=geo[h].distance(geo[k])
        if dist>target+.50:continue
        if 'v' not in (t,T) and t!=T:target=min(target+.001, max(.101+r+R,dist))
        elif t==T=='t':target=max(min(dist,target+.001),r+R+.111)
        else:target+=.0015
        if max(W[a],W[b],W[c],W[d])==0:continue
        for i,j,u,z in [(a,b,c,d),(c,d,a,b)]:
            for e in set([i,j]):
                constraints.append((e,u,z,target))
    C=np.array(constraints);I,J,K=C[:,:3].astype(int).T
    d,_,_=distance(old)
    active=set(np.r_[I[d<C[:,3]-1e-7],J[d<C[:,3]-1e-7],K[d<C[:,3]-1e-7]])
    active.update([i for i,(x,y) in enumerate(old) if y>99 or x>167])
    for it in range(2):
        mask=np.isin(I,list(active))|np.isin(J,list(active))|np.isin(K,list(active))
        active.update(np.r_[I[mask],J[mask],K[mask]])
    active=np.array(sorted(i for i in active if W[i]>0))
    mask=np.isin(I,active)|np.isin(J,active)|np.isin(K,active)
    I,J,K=I[mask],J[mask],K[mask];targets=C[mask,3]
    scale=W[active,None]**.5

    z=np.zeros(2*len(active))
    for pen in ([150,5000] if step<steps else [200,3000,75000,400000]):
        result=minimize(fun,z,args=(pen,),method='L-BFGS-B',jac=True,options={'maxiter':85 if step<steps else 450,'ftol':1e-12})
        z=result.x
    new=old.copy();new[active]+=z.reshape(-1,2)*scale
    print('step',step,len(active),round((distance(new)[0]-targets).min(),5),round(np.max(abs(new-old)),4),flush=True)
    old=new.copy()
new=np.round(new,5)
dd=distance(new)[0]-targets
skew=np.bincount(CH,sign*np.linalg.norm(new[A]-new[B],axis=1))
print('skew mm',max(abs(skew)))

print(len(active),len(I),dd.min(),sum(dd<-.001),np.max(abs(old-new)))
for k in np.argsort(dd)[:12]:
 if dd[k]<-.0005:print(round(dd[k],4), old[I[k]],old[J[k]],old[K[k]])
# extract checks skew
def sub(m):
    a=m[0];ids=iter(records[m.start()])
    def coord(g):
        i=next(ids);x,y=new[i]
        return f'({g[1]} {x:.5f} {y:.5f})'
    return re.sub(r'\((at|start|end) [-\d.]+ [-\d.]+\)',coord,a).replace('(size 0.41)','(size 0.51)').replace('(drill 0.2)','(drill 0.30)')
Path('sg32.kicad_pcb').write_text(re.sub(pat,sub,s).replace('REV A   Q21','REV A   Q28'),encoding='utf8')
for c in ns['classes']:
    if c['via_drill']==.2:c.update(via_diameter=.51,via_drill=.30)
pr['board']['design_settings']['rules'].update(min_via_diameter=.51,min_through_hole_diameter=.30)
Path('sg32.kicad_pro').write_text(json.dumps(pr,indent=2),encoding='utf8')


