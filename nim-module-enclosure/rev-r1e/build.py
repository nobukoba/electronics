"""NIM 1-width qualification prototype, mm. Python 3 + CadQuery 2.x."""
from pathlib import Path
import cadquery as cq
from cadquery import Vector
import json, math
OUT=Path(__file__).resolve().parent
W=31.4; H=199.6; D=245.7; FPW=34.2; FPH=221.3
T=1.5; R=1.5; RO=T+R; X=W/2; Z=H/2
YF=3.; YB=D-T; CY=-60.5
# The Y=0 plane is the front face; rear face at Y=D. +Z is up.
def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,Vector(x0,y0,z0))
def cyl(r,h,p,d):
    return cq.Solid.makeCylinder(r,h,Vector(*p),Vector(*d))
def fuse(shapes):
    s=shapes[0]
    for p in shapes[1:]: s=s.fuse(p)
    return s.clean()
def cut(s,tools):
    for t in tools: s=s.cut(t)
    return s.clean()
def bend_y(cx,cz,y0,y1,sx,sz):
    a=cyl(RO,y1-y0,(cx,y0,cz),(0,1,0)).cut(cyl(R,y1-y0,(cx,y0,cz),(0,1,0)))
    bx=sorted((cx,cx+sx*RO)); bz=sorted((cz,cz+sz*RO))
    return a.intersect(box(*bx,y0,y1,*bz))
def bend_z(cx,cy,z0,z1,sx,sy):
    a=cyl(RO,z1-z0,(cx,cy,z0),(0,0,1)).cut(cyl(R,z1-z0,(cx,cy,z0),(0,0,1)))
    bx=sorted((cx,cx+sx*RO)); by=sorted((cy,cy+sy*RO))
    return a.intersect(box(*bx,*by,z0,z1))
def drill(x,y,z,axis,d=3.3,span=5):
    vec={'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[axis]
    p=tuple(v-span/2*u for v,u in zip((x,y,z),vec))
    return cyl(d/2,span,p,vec)
def csink(p,d):
    return cq.Solid.makeCone(2.9,1.65,1.25,Vector(*p),Vector(*d))
def slot_z(x,y,z0,z1,w=4.5,L=23):
    a=L-w
    return fuse([box(x-w/2,x+w/2,y-a/2,y+a/2,z0,z1),cyl(w/2,z1-z0,(x,y-a/2,z0),(0,0,1)),cyl(w/2,z1-z0,(x,y+a/2,z0),(0,0,1))])

import itertools, struct, zipfile
lo,hi=YF,YB-RO
seat=X-T
edge=83
lid=96.5
locks=list(itertools.product((26,123,221),(-89,89)))
frame=[box(-X,-X+T,lo,hi,-Z+RO,Z-RO)]
holes=[]
for s in (-1,1):
    z=s*(Z-RO)
    frame.extend([bend_y(-X+RO,z,lo,hi,-1,s),
                  box(-X+RO,seat-RO,lo,hi,*sorted((s*Z,s*(Z-T)))),
                  bend_y(seat-RO,z,lo,hi,1,s),
                  box(seat-T,seat,lo,hi,*sorted((s*edge,z)))])
    for x,y in itertools.product((-7.25,-.75,5.75),[21.6+25.5*i for i in range(9)]):
        holes.append(slot_z(x,y,s*Z-2,s*Z+2,w=4,L=21))
mount_z=(-72,72)
for z in mount_z:
    holes.extend([drill(-X,13,z,'x'),csink((-X,13,z),(1,0,0))])
for y,z in itertools.product((30,210),(-65,65)):
    holes.extend([drill(-X,y,z,'x'),csink((-X,y,z),(1,0,0))])
cover=box(seat,X,lo,hi-.5,-lid,lid)
for y,z in locks:
    holes.append(drill(seat,y,z,'x',4.25))
    cover=cut(cover,[drill(X,y,z,'x'),csink((X,y,z),(-1,0,0))])
front=box(-FPW/2,FPW/2,0,YF,-FPH/2,FPH/2)
rear=box(-X+.2,X-.2,YB,D,-Z+.2,Z-.2)
tools=[box(-10.005,10.005,YB-1,D+1,CY-25.72,CY+25.72)]
for s in (-1,1):
    a,b=sorted((CY+s*25.72,CY+s*28.97))
    tools.append(box(-1.65,1.65,YB-1,D+1,a,b))
    tools.append(drill(0,(YB+D)/2,CY+s*28.97,'y',3.3))
    for x in (-5.945,5.945):tools.append(drill(x,(YB+D)/2,CY+s*28.97,'y',3.3))

rear=cut(rear,tools)
front=cut(front,[drill(0,1.5,z,'y',6.53) for z in (-105.25,105.25)])
panels=[]
for sign,cy,bottom,rows,panel,face in [
        (-1,lo,-80,(-72,72),front,0),(1,hi,-20,(0,72),rear,D)]:
    a,b=sorted((cy+sign*RO,cy+sign*R))
    if sign>0:
        low,high=bottom,80
        frame.extend([bend_z(-X+RO,cy,low,high,-1,sign),
                  box(-X+RO,12,a,b,low,high)])
    for x,z in itertools.product((-7,7),rows):
        if sign>0: holes.append(drill(x,(a+b)/2,z,'y',4.25))
        panel=cut(panel,[drill(x,(a+b)/2,z,'y',span=12),
                         csink((x,face,z),(0,-sign,0))])
    panels.append(panel)
names=['01_frame','02_cover','03_front','04_rear']
assembly=cq.Assembly(name='R1E')
parts=[]
report={}
def read(name,n):
    p=cq.importers.importStep(str(OUT/(name+'.step'))).val()
    assert p.isValid() and len(p.Solids())==n,name
    b=p.BoundingBox()
    report[name]=dict(solids=n,xyz_mm=[round(v,3) for v in (b.xlen,b.ylen,b.zlen)])
    return p
for name,p in zip(names,[cut(fuse(frame),holes),cover,*panels]):
    cq.exporters.export(p,str(OUT/(name+'.step')))
    parts.append(read(name,1))
    assembly.add(parts[-1],name=name)
group=cq.Compound.makeCompound(parts)
def overlap(p,q):
    v=abs(p.intersect(q).Volume())
    assert v<.01,v
    return round(v,6)
report['pairs_mm3']={f'{i+1}-{j+1}':overlap(p,q) for (i,p),(j,q) in
                     itertools.combinations(enumerate(group.Solids()),2)}
base,door,f,r=parts
pcb=box(-10,10,18,220,-75,75)
report['pcb_box_mm3']=[overlap(p,pcb) for p in parts]
report['window_to_frame_mm3']=overlap(base,box(-10.005,10.005,hi-15,D,CY-25.72,CY+25.72))
report['side_insertion_mm3']={dx:[overlap(door.translate((dx,0,0)),q)
                                for q in (base,f,r,pcb)] for dx in (80,30,10,2,.5,0)}
# Idealized installation envelopes. Smooth shank and clearance bore, no threads.
screws, nuts = [], []
# Identical 1.5 mm 90-degree angle brackets. Local Z=0 is the centre.
bracket=fuse([box(-14.2,-12.7,6,19,-8,8),
              bend_z(-11.2,6,-8,8,-1,-1),
              box(-11.2,12,3,4.5,-8,8)])
bracket=cut(bracket,[drill(x,3.75,0,'y',4.25) for x in (-7,7)]+
            [drill(-13.45,13,0,'x',4.25)])
cq.exporters.export(bracket,str(OUT/'05_angle.step'))
bracket=read('05_angle',1)
angles=[bracket.translate((0,0,z)) for z in mount_z]
for i,p in enumerate(angles):
    assembly.add(p,name=f'05_angle_{i}')
assembly.save(str(OUT/'R1E.step'))
sheet=read('R1E',6)
report['mass_g']=round(sheet.Volume()*.00268,1)
report['sheet_pairs_mm3']=[overlap(a,b) for a,b in itertools.combinations(sheet.Solids(),2)]
# A flat sheet with a constant thickness except for the through holes and countersinks.
assert report['03_front']['xyz_mm']==[FPW,YF,FPH]
report['front_bends']=0
assert report['R1E']['xyz_mm']==[FPW,D,FPH]
# End faces must coincide with the actual rear face of the front panel.
def contact(p):
    face_y=f.BoundingBox().ymax
    bounds=p.BoundingBox()
    gap=bounds.ymin-face_y
    assert abs(gap)<1e-5 and bounds.xmin>=-FPW/2 and bounds.xmax<=FPW/2
    assert bounds.zmin>=-FPH/2 and bounds.zmax<=FPH/2
    area=sum(a.Area() for a in p.Faces() if abs(a.BoundingBox().ymax-face_y)<1e-5)
    assert area>0
    return dict(gap_mm=round(abs(gap),5),contact_mm2=round(area,2))
report['front_joint']={key:contact(p) for key,p in zip(('frame','cover','lower','upper'),[base,door,*angles])}
assert abs(report['front_joint']['cover']['contact_mm2']-193*T)<.01

full = cq.Assembly(name='R1E_fit')
for name,p in zip(names,parts):
    full.add(p,name=name)
for i,p in enumerate(angles):
    full.add(p,name=f'05_angle_{i}',color=cq.Color('#d8aa58'))
def fastener(origin,direction,thickness,label):
    length = 8 if thickness == 3 else 6
    def pos(t):
        return tuple(v+t*a for v,a in zip(origin,direction))
    screw = cq.Solid.makeCone(2.9,1.5,1.4,Vector(*origin),Vector(*direction)).fuse(
        cyl(1.5,length-1.4,pos(1.4),direction)).clean()
    screws.append(screw)
    full.add(screw,name='M3_'+label,color=cq.Color('#387a98'))
    back = thickness+T
    nut = cyl(3.2,3,pos(back),direction).fuse(cyl(2.1,1,pos(back-1),direction)).cut(
        cyl(1.55,6,pos(back-2),direction)).clean()
    nuts.append(nut)
    full.add(nut,name='nut_'+label,color=cq.Color('#ca862b'))

for i,(y,z) in enumerate(locks):
    fastener((X,y,z),(-1,0,0),T,f'side_{i}')
for i,(x,z) in enumerate(itertools.product((-7,7),(-72,72))):
    fastener((x,0,z),(0,1,0),YF,f'front_{i}')
for i,(x,z) in enumerate(itertools.product((-7,7),(0,72))):
    fastener((x,D,z),(0,-1,0),T,f'rear_{i}')

for i,z in enumerate(mount_z):
    fastener((-X,13,z),(1,0,0),T,f'angle_{i}')
full.save(str(OUT/'R1E_fit.step'))
fit=read('R1E_fit',38)
assert report['R1E_fit']['xyz_mm']==[FPW,D,FPH]
def near(a,b):
    return all(getattr(a,p+'min') < getattr(b,p+'max') and
               getattr(b,p+'min') < getattr(a,p+'max') for p in 'xyz')
solids=[(p,p.BoundingBox()) for p in fit.Solids()]
candidates=[overlap(p,q) for (p,a),(q,b) in itertools.combinations(solids,2) if near(a,b)]
report['fit_check']=dict(pairs=len(solids)*(len(solids)-1)//2,boolean_tests=len(candidates),max_mm3=max(candidates))
# Conservative panel component envelope plus board, no holes in blank panel.
controls=box(-10,10,3,17,-60,60)
for key,probe in [('controls',controls),('pcb',pcb)]:
    report[key+'_fit_max_mm3']=max([0]+[overlap(p,probe) for p,b in solids
                                        if near(b,probe.BoundingBox())])
report['controls_to_pcb_mm']=round(controls.distance(pcb),3)
report['front_opening_z_mm']=[-64,64]
# A deeper rear projection can occupy the same space as the PCB.
long_body=cyl(8,25,(0,3,0),(0,1,0))
report['example_25mm_body_pcb_conflict_mm3']=round(long_body.intersect(pcb).Volume(),2)
assert report['example_25mm_body_pcb_conflict_mm3']>0
# Remove six cover screws first. All nuts stay on the frame or brackets.
stationary=angles+nuts+screws[6:]+[controls]
report['hardware_insertion_mm3']={}
for dx in (80,30,10,2,.5,0):
    moving=door.translate((dx,0,0))
    report['hardware_insertion_mm3'][dx]=max([0]+[overlap(moving,p) for p in stationary
                                      if near(moving.BoundingBox(),p.BoundingBox())])
area=27*(17*4+math.pi*4)
report['vents_per_face']=dict(count=27,open_mm2=round(area,2),increase_pct=round(100*(area/1442.469-1),1))

for name,objects in [('assembled',parts+angles+screws+nuts),('insertion',[base,door.translate((35,0,0)),f,r]+stationary[:-1]),
                     ('exploded',[base,door.translate((110,0,0)),f.translate((0,-55,0)),r.translate((0,55,0))]+[p.translate((0,-25,0)) for p in angles])]:
    path=OUT/(name+'.stl')
    assert cq.Compound.makeCompound(objects).exportStl(str(path),tolerance=.1,angularTolerance=.3,ascii=False)
    data=path.read_bytes()
    assert 84+50*struct.unpack_from('<I',data,80)[0]==len(data)<10000000
(OUT/'validation.json').write_text(json.dumps(report,indent=2))
print(report)
if (OUT/'RFQ.txt').exists():
    with zipfile.ZipFile(OUT/'R1E_RFQ.zip','w',zipfile.ZIP_DEFLATED) as z:
        for file in [*(n+'.step' for n in names),'05_angle.step','R1E.step','RFQ.txt','BOM.csv','validation.json']:
            z.write(OUT/file,file)
