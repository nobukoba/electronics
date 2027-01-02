import FreeCAD as F,Part,csv
V=F.Vector
def region(x,y,z,w,h,e=0):
 return Part.makeBox(w+2*e,62,h+2*e,V(x-w/2-e,y-e,z-h/2-e))
def offset(u,o):
 d=u.distToShape(o)[0]
 return round(d,5) if d>1e-6 else (-1 if abs(u.common(o).Volume)>1e-6 else 0)
s=Part.read('wide-fit.step').Solids
assert len(s)==36
b=s[10]; assert abs(b.BoundBox.YLength-55.45)<.001
trim=b.cut(Part.makeBox(16.5,4,4,V(-1,52.35,4)))
front=Part.makeBox(41,5,19,V(-5,49,1))
resin=Part.makeCompound([q.common(front) for q in s[:2]])
old=Part.makeCompound([q.common(front) for q in Part.read('M62R-fit.step').Solids[:2]])
def barrel(r,y):return Part.makeCylinder(r,62,V(21.875,y,10.6),V(0,1,0))
with open('fit.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('USB_W USB_H shoulder delta USB_old_case USB_wide_case USB_PCB USB_trim_PCB USB_DC12 USB_DC14 USB_DC13.4 DC12_case DC12_PCB DC14_case DC14_PCB'.split())
 for width,height,shoulder in [(14.4,7.52,.40),(14.4,7.52,1.25),(14.4,7.52,1.85),(14,7,1.25),(15,8,1.25),(16,8,1.25)]:
  for e in [0,.25]:
   u=region(7.575,52.25+shoulder,8.76,width,height,e)
   d=region(21.875,53.8,10.6,12,11.6,e)
   big=barrel(7+e,53.8-e)
   mid=region(21.875,53.8,10.6,13.4,12.9,e)
   row=[width,height,shoulder,e,*[offset(u,o) for o in (old,resin,b,trim,d,big,mid)],*[offset(q,o) for q in [d,big] for o in [resin,b]]]
   print(row,flush=True);w.writerow(row);f.flush()
   if width==14.4 and shoulder>=1.25:assert min(row[i] for i in (5,6,8,11,12))>0
for e in (0,.25):
 for name,t in [('USB nose',region(7.575,52.25,8.76,8.4,2.46,e)),('DC barrel external',barrel(2.75+e,52.5-e)),('DC shoulder 0.5',region(21.875,53,10.6,12,11.6,e))]:
  print(name,e,'resin pcb',offset(t,resin),offset(t,b))
