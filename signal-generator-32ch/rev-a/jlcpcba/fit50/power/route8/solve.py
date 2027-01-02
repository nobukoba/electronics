"""Minimise shifts of front copper and passives. Preserve grid angles, vias, LVDS lengths, mask and land sizes."""
import json,math,collections
import numpy as np
from shapely import LineString,Point,Polygon,STRtree
from shapely.ops import nearest_points
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
T,P,V=json.load(open('../route7/sg32.json'))
# Exit PG2 and VBUS inside source pads before bending past the adjacent lead.
def reroute(n,old,pts,w):
 for a in old:
  ix,=[i for i,row in enumerate(T) if row[0]==n and row[1]=='F.Cu' and row[2]==list(a)]
  T.pop(ix)
 for a,b in zip(pts,pts[1:]):T.append([n,'F.Cu',list(a),list(b),w])
reroute('/VBUS',[(19.7,7.6),(19.260402,8.039598),(18.860402,8.039598),(18.8,8.1)],[(19.7,7.6),(19.05,7.6),(18.8,7.85),(18.8,9)],.16)
reroute('/PG2',[(12.1,26.2),(11.651002,26.648998),(11.363342,26.648998),(11.2,26.81234)],[(12.1,26.2),(11.7,26.2),(11.2,26.7),(11.2,27.8)],.125)
reroute('/FCS_B',[(59.9,9.6),(61.7,9.6),(62.2,10.1),(61.5,10.8),(61.1,10.8)],[(59.9,9.6),(60.4,10.1),(61.5,10.1),(61.5,10.4),(60.7,11.2)],.125)
classes={r['pattern']:r['netclass'] for r in json.load(open('sg32.kicad_pro'))['net_settings']['netclass_patterns']}
def clr(n):return .1 if n.startswith('/CH') else {'Logic':.125,'Dense':.1}.get(classes.get(n),.2)
cost=[];bounds=[];E=[];C=[];slack={}
def var(c,a=0,b=None):
 cost.append(c);bounds.append((a,b));return len(cost)-1
def movable(m,c):
 i=var(0,-m,m)
 if m:
  j=var(c)
  for s in [-1,1]:C.append(([(i,s),(j,-1)],0))
 return i
D=collections.Counter((n,l,*p) for n,l,a,b,w in T for p in [a,b])
locked={tuple(p) for n,p,*_ in V}
X={};S=[];A=[];F=[];Q={}
for k,d in D.items():
 n,l,x,y=k
 m=.095 if l=='F.Cu' and d<=2 and (x,y) not in locked and not n.startswith('/CH') else 0
 if n=='/CH22_N' and 44.35<=x<=45.5 and 28.55<=y<=30.2:m=.045
 if d==1 and m:
  if not any(n==nn and Polygon(g).buffer(-.105).contains(Point(x,y)) for nn,r,s,g in P):m=0
 X[k]=[movable(m,25 if n.startswith('/CH') else 1.5 if d==1 else 1) for _ in range(2)]
for i,(n,l,a,b,w) in enumerate(T):
 u,v=X[n,l,*a],X[n,l,*b]
 if w>=.19:
  for k in u+v:bounds[k]=(0,0)
 t=math.dist(a,b);x,y=[round((q-p)/max(abs(b[0]-a[0]),abs(b[1]-a[1]))) for p,q in zip(a,b)]
 E.append(([(u[0],y),(v[0],-y),(u[1],-x),(v[1],x)],0))
 C.append(([(u[0],x),(v[0],-x),(u[1],y),(v[1],-y)],(t-min(.06,t))*math.hypot(x,y)))
 F.append((n,l,w/2,'t'));S.append(LineString([a,b]));A.append([(a,u),(b,v)])
for n,r,s,g in P:
 name=r.split('.')[0]
 if name not in Q:
  m=.063 if name.startswith(('C','R')) and name[1:].isdigit() else 0
  Q[name]=[movable(m,4) for _ in range(2)]
 F.append((n,'F.Cu' if s else None,0,r));S.append(Polygon(g));A.append([(None,Q[name])])
for n,p,r,d in V:
 F.append((n,None,r,'v'));S.append(Point(p));A.append([(p,[])])
tree=STRtree(S)
for i,(n,l,h,f) in enumerate(F):
 if l!='F.Cu':continue
 for j in tree.query(S[i],predicate='dwithin',distance=.78+h):
  if j<=i:continue
  m,y,r,g=F[j]
  if y and y!=l:continue
  d=S[i].distance(S[j]);gap=d-r-h
  if d<1e-8 or n==m and gap<.00001:continue
  if f=='t':
   need=max(clr(n),clr(m),.125 if g=='v' else 0)
   if g=='t' and n!=m:need=max(need,.106)
   if n==m:need=.106
   if n==m and g not in ['v','t']:need=0
   if not m:need=.26
   if n=='/PG2' and g.startswith('U5.'):need=.12
  else:need=.201 if g=='v' else .21
  need=min(gap,need)
  target=need
  if f=='t' and g not in ['t','v'] and not g.startswith(('U1.','J1.','TP')) and n!=m:
   target=max(target,.156)
  if gap>target+.28:continue
  if not any(bounds[k][1] for _,u in A[i]+A[j] for k in u) and target<=gap:continue
  p,q=nearest_points(S[i],S[j])
  e=((p.x-q.x)/d,(p.y-q.y)/d)
  term=[]
  if target>need:
   a=var(20000,0,target-need);slack[a]=(n,g,gap);term=[(a,-1)]
  for pt,u in A[i]:
   for qt,v in A[j]:
    z=sum((a-b)*c for a,b,c in zip(pt or p.coords[0],qt or q.coords[0],e))
    C.append((term+list(zip(u,[-e[0],-e[1]]))+list(zip(v,e)),max(z,gap+r+h)-target-r-h))
def sparse(rows):
 ii=[];jj=[];v=[]
 for i,(row,rhs) in enumerate(rows):
  for k,c in row:
   ii.append(i);jj.append(k);v.append(c)
 return coo_matrix((v,(ii,jj)),shape=(len(rows),len(cost))).tocsr(),np.array([b for r,b in rows])
res=linprog(cost,*sparse(C),*sparse(E),bounds,method='highs')
assert res.success,res.message
v=np.round(res.x,6)
for i,t in slack.items():
 if v[i]>.00001:print(t,round(.156-v[i],5))
def move(n,l,p):return [round(float(x+v[k]),6) for x,k in zip(p,X[n,l,*p])]
out=[]
for i,(n,l,a,b,w) in enumerate(T):
 u=move(n,l,a);z=move(n,l,b)
 if (a,b)!=(u,z):out.append([n,l,a,b,u,z,w])
 T[i]=[n,l,u,z,w]
shift={n:list(v[u]) for n,u in Q.items() if any(v[u])}
print(len(out),shift)
raw=json.load(open('../route7/sg32.json'))[0]
json.dump([[r for r in raw if r not in T],[r for r in T if r not in raw],shift],open('changes.json','w'),indent=1)
