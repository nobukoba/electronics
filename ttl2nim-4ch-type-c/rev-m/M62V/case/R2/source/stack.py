import FreeCAD as F,Part,csv,pathlib,math
V=F.Vector
L=int(pathlib.Path.cwd().name)
s=Part.read('fit.step').Solids
lo=s[0].optimalBoundingBox().ZMin
hi=s[1].optimalBoundingBox().ZMax
with open('stack.csv','w',newline='') as f:
 w=csv.writer(f)
 w.writerow('hole length head head_min nut nut_min tip tip_min pass pass_min thread_min acceptable'.split())
 for j,hole in enumerate(['H2','H1','H4','H3']):
  a,b=[i.optimalBoundingBox() for i in s[2+j*2:4+j*2]]
  x,y=a.Center.x,a.Center.y
  assert abs(a.ZLength-L)<.001
  p=[V(x+5.5/math.sqrt(3)*math.cos(j*math.pi/3),y+5.5/math.sqrt(3)*math.sin(j*math.pi/3),lo-4) for j in range(6)]
  nut=Part.Face(Part.makePolygon(p+[p[0]])).extrude(V(0,0,b.ZMax-lo+3.999))
  tool=Part.makeCylinder(3.1,15,V(x,y,a.ZMax+.01))
  for i,t in enumerate([nut,tool]):
   vol=abs(s[i].common(t).Volume)
   print(hole,['nut','driver'][i],round(vol,6))
   assert vol<1e-5
  for n in (14,15,16,17,18,19,20):
   head=hi-a.ZMax
   nut=b.ZMin-lo
   tip=a.ZMax-n-lo
   through=nut-tip
   thread=max(0,2.30-.40-max(0,.5-(through-.76)))
   ok=min(head-.20,nut-.10,tip-.66,through-.76,thread-1.8)>0
   w.writerow([hole,n]+[round(i,3) for i in (head,head-.20,nut,nut-.10,tip,tip-.66,through,through-.76,thread)]+[ok])
   assert ok==(n==L)
print('done')
