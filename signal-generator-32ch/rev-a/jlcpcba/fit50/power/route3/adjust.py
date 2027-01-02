import json,math,collections
import numpy as np
from shapely import LineString,Point,Polygon,STRtree
from shapely.ops import nearest_points
from scipy.optimize import linprog,milp,Bounds,LinearConstraint
from scipy.sparse import coo_matrix
T,P,V=json.load(open('raw.json'))
G=json.load(open('before.json'))
classes={r['pattern']:r['netclass'] for r in json.load(open('sg32.kicad_pro'))['net_settings']['netclass_patterns']}
def clr(n):return .1 if n.startswith('/CH') else {'Logic':.125,'Dense':.1}.get(classes.get(n),.2)
cost=[];bounds=[];E=[];C=[]
def var(c,a=0,b=None):
 cost.append(c);bounds.append((a,b));return len(cost)-1
def mag(i,c):
 j=var(c)
 for s in [-1,1]:C.append(([(i,s),(j,-1)],0))
D=collections.Counter((n,l,*p) for n,l,a,b,w in T for p in [a,b])
locked={tuple(p) for n,p,*_ in V}
X={}
for k,d in D.items():
 n,l,x,y=k
 m=(.31 if n in G else .13 if l=="F.Cu" and n in ["/1V0","/USB3V3","/2V5"] else .049) if d==2 and (x,y) not in locked else 0
 X[k]=[var(0,-m,m) for _ in range(2)]
 if m:
  for i in X[k]:mag(i,1 if n in G else 3)
nx=max(max(v) for v in X.values())+1
W=[];F=[];A=[];S=[];H=collections.defaultdict(list)
L={n:sum(math.dist(a[:2],b[:2])+abs([0,.838,1.58][a[2]]-[0,.838,1.58][b[2]]) for a,b in zip(g,g[1:])) for n,g in G.items()}
for i,(n,l,a,b,w) in enumerate(T):
 u,v=X[n,l,*a],X[n,l,*b]
 if w>=.19:
  for k in u+v:bounds[k]=(0,0)
 t=math.dist(a,b);x,y=[(q-p)/t for p,q in zip(a,b)]
 E.append(([(u[0],y),(v[0],-y),(u[1],-x),(v[1],x)],0))
 h=[(u[0],-x),(v[0],x),(u[1],-y),(v[1],y)]
 H[n]+=h
 C.append(([(k,-z) for k,z in h],t-min(.048,t*.65)))
 j=var(-1 if w==.1 else 0,0,.008 if w==.1 else 0);W.append(j)
 if n=='/1V0' and l=='F.Cu' and a in ([53.5,19.9],[53.,19.1],[53.1,19.9],[54.5,20.6]) and w==.16:
  bounds[j]=(-.024,0);cost[j]=-40
 if w==.1:bounds[j]=(.0036,.008)
 if w==.1:C.append(([(j,-1),(var(3000),-1)],-.006))
 F.append((n,l,w/2,'t'));S.append(LineString([a,b]));A.append([(a,u),(b,v)])
for n,p,r,d in V:
 F.append((n,None,r,'v'));S.append(Point(p));A.append([])
for n,r,s,g in P:
 F.append((n,'F.Cu' if s else None,0,r));S.append(Polygon(g));A.append([])
for n in G:
 if n[-1]!='P':continue
 m=n[:-1]+'N'
 j=var(10000)
 for s in [1,-1]:
  C.append(([(k,c*s) for k,c in H[n]]+[(k,-c*s) for k,c in H[m]]+[(j,-1)],s*(L[m]-L[n])))
tree=STRtree(S)
for i,(n,l,a,b,w) in enumerate(T):
 for j in tree.query(S[i],predicate='dwithin',distance=1.1+w/2):
  if i==j or j<i:continue
  m,y,r,f=F[j]
  if y and y!=l:continue
  d=S[i].distance(S[j]);gap=d-r-w/2
  if n==m and gap<.00001:continue
  if d<1e-8:continue
  need=max(clr(n),clr(m),.125 if f=='v' else 0)
  if n==m:need=.106
  if not m:need=.26
  if n=='/PG2' and f.startswith('U5.'):need=.12
  need=max(.10001,min(need,gap)) if n!=m else min(need,gap)
  if gap>need+.90:continue
  p,q=nearest_points(S[i],S[j])
  e=((p.x-q.x)/d,(p.y-q.y)/d)
  term=[(W[i],.5)]
  if j<len(W):term.append((W[j],.5))
  target=max(.106,need)
  if target>need+1e-9:term.append((var(1500 if m==n and f=="t" and w==.16 else 130 if m==n else 3500,0,target-need),-1))
  for pt,u in A[i]:
   for qt,v in A[j] or [(q.coords[0],[])]:
    z=sum((a-b)*c for a,b,c in zip(pt,qt,e))
    if z>target+r+w/2+.90:continue
    C.append((term+list(zip(u,[-e[0],-e[1]]))+list(zip(v,e)),z-target-r-w/2))
def sparse(rows):
 ii=[];jj=[];v=[]
 for i,(row,rhs) in enumerate(rows):
  for k,c in row:
   ii.append(i);jj.append(k);v.append(c)
 return coo_matrix((v,(ii,jj)),shape=(len(rows),len(cost))).tocsr(),np.array([b for r,b in rows])
B,b=sparse(E)
print(len(cost),len(C),flush=True)
res=linprog(cost,*sparse(C),B,b,bounds,method='highs')
assert res.success,res.message
v=res.x
a=np.round(v[:nx]*1e6)
fix=np.array([b==(0,0) or abs(x)<.1 for b,x in zip(bounds,a)])
R=milp(np.zeros(nx),integrality=1,bounds=Bounds(a-2*(~fix),a+2*(~fix)),constraints=LinearConstraint(B[:,:nx],0,0))
assert R.success
v[:nx]=np.round(R.x)/1e6
def move(n,l,p):return [round(x+v[k],6) for x,k in zip(p,X[n,l,*p])]
out=[]
for i,(n,l,a,b,w) in enumerate(T):
 u=move(n,l,a);z=move(n,l,b);s=round(w+v[W[i]],6)
 if (a,b,w)!=(u,z,s):out.append([n,l,a,b,u,z,s])
print(len(out),collections.Counter(round(w+v[W[i]],5) for i,(*_,w) in enumerate(T)))
for n in G:
 if n.endswith('_P'):
  def length(m):return L[m]+sum(v[k]*c for k,c in H[m])
  d=length(n)-length(n[:-1]+'N')
  if abs(d)>.00001:print(n,d)
json.dump(out,open('changes.json','w'))
