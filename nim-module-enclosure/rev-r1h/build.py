"""NIM 1-width qualification prototype, mm. Python 3 + CadQuery 2.x."""
from pathlib import Path
import cadquery as cq
from cadquery import Vector
import json, math
OUT=Path(__file__).resolve().parent
W=31.4; H=199.6; D=245.7; FPW=34.2; FPH=221.3
T=1.5; R=1.25; RO=T+R; X=W/2; Z=H/2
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
lo,hi=YF,YB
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
for y,z in itertools.product((30,210),(-65,65)):
    holes.extend([drill(-X,y,z,'x'),csink((-X,y,z),(1,0,0))])
cover=box(seat,X,lo,hi,-lid,lid)
for y,z in locks:
    holes.append(drill(seat,y,z,'x',2.5))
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
# Front and rear tabs are formed out of the left wall. Relieve BOTH ends
# of each bend. Keep the rest of the wall and both horizontal faces full length.
tab_half=8
relief_w=3.0
relief_depth=6.5
for sign,end,rows,panel,face in [
        (-1,YF,(-72,72),front,0),(1,YB,(0,72),rear,D)]:
    cy=end-sign*RO
    a,b=sorted((end,end-sign*T))
    for center in rows:
        low,high=center-tab_half,center+tab_half
        # Remove the rectangular web under the bend, then add a true annular elbow.
        frame[0]=frame[0].cut(box(-X-1,-X+T+1,*sorted((end+sign,cy)),low,high))
        for edge,side in ((low,-1),(high,1)):
            rad=relief_w/2
            mid=end-sign*(relief_depth-rad)
            slot=box(-X-1,-X+T+1,*sorted((end+sign,mid)),
                     *sorted((edge,edge+side*relief_w)))
            tip=cyl(rad,T+2,(-X-1,mid,edge+side*rad),(1,0,0))
            frame[0]=frame[0].cut(slot.fuse(tip))
        frame.extend([bend_z(-X+RO,cy,low,high,-1,sign),
                      box(-X+RO,12,a,b,low,high)])
    for x,center in itertools.product((-7,7),rows):
        holes.append(drill(x,(a+b)/2,center,'y',3.3))
        panel=cut(panel,[drill(x,(a+b)/2,center,'y',span=12),
                             csink((x,face,center),(0,-sign,0))])
    panels.append(panel)
names=['01_frame','02_cover','03_front','04_rear']
assembly=cq.Assembly(name='R1H')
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
assembly.save(str(OUT/'R1H.step'))
sheet=read('R1H',4)
report['mass_g']=round(sheet.Volume()*.00268,1)
report['sheet_pairs_mm3']=[overlap(a,b) for a,b in itertools.combinations(sheet.Solids(),2)]
# A flat sheet with a constant thickness except for the through holes and countersinks.
assert report['03_front']['xyz_mm']==[FPW,YF,FPH]
report['front_bends']=0
assert report['R1H']['xyz_mm']==[FPW,D,FPH]
# Intersect coplanar faces, NOT the bounding rectangles. Rear plate is inset
# 0.2 mm on each edge. Exclude bores, the cutout, reliefs and the bend radii.
def plane_faces(p,y):
    return [face for face in p.Faces() if face.geomType()=='PLANE' and
            max(abs(v-y) for v in (face.BoundingBox().ymin,face.BoundingBox().ymax))<1e-5]
for name,panel,end in [('front',f,YF),('rear',r,YB)]:
    data={}
    for key,part in [('frame',base),('cover',door)]:
        area=sum(a.intersect(b).Area() for a in plane_faces(part,end)
                 for b in plane_faces(panel,end))
        gap=part.distance(panel)
        assert gap<1e-5 and area>0,(name,key,area,gap)
        if key=='cover':
            assert abs(area-2*lid*(T-(.2 if name=='rear' else 0)))<.01
        data[key]=dict(min_gap_mm=round(gap,5),contact_mm2=round(area,2))
    report[name+'_joint']=data
report['local_relief_mm']=dict(tab_outer_radius=RO,slot_width=relief_w,
    slot_depth=relief_depth,slots_per_end=4,straight_left_edge_total_per_end=round(2*(Z-RO)-4*(tab_half+relief_w),3))
report['rear_bends']=0

full = cq.Assembly(name='R1H_fit')
for name,p in zip(names,parts):
    full.add(p,name=name)
def fastener(origin,direction,thickness,label):
    side = direction[0] != 0
    length = 4 if side else 8 if thickness == 3 else 6
    def pos(t):
        return tuple(v+t*a for v,a in zip(origin,direction))
    screw = cq.Solid.makeCone(2.9,1.5,1.4,Vector(*origin),Vector(*direction)).fuse(
        cyl(1.25 if side else 1.5,length-1.4,pos(1.4),direction)).clean()
    screws.append(screw)
    full.add(screw,name='M3_'+label,color=cq.Color('#387a98'))
    # Side screws use a simplified thread core through the 2.5 pilot.
    radius=1.25 if side else 1.65
    mid=cq.Vertex.makeVertex(*pos(thickness+T/2))
    assert abs(base.distance(mid)-radius)<1e-5
    assert overlap(base,cyl(radius-.001,T,pos(thickness),direction))==0
    if side:
        return
    back = thickness+T
    # Across flats 5.5, thickness 2.4. Flats parallel to X for side access.
    nut = (cq.Workplane('XZ',origin=pos(back)).polygon(6,11/math.sqrt(3))
           .extrude(-direction[1]*2.4).val().cut(cyl(1.5,4,pos(back-.5),direction)))
    assert length>=back+2.4
    # Slide a thin straight fork in from +X before fitting the outer nut.
    x,y,z=pos(back+1.2)
    fork=box(x-5,40,y-1,y+1,z-5.5,z+5.5).cut(
        box(x-3.3,41,y-2,y+2,z-2.8,z+2.8))
    for other in [base,nut,*nuts,*screws[6:]]:
        assert overlap(fork,other)==0
    nuts.append(nut)
    full.add(nut,name='nut_'+label,color=cq.Color('#ca862b'))

for i,(y,z) in enumerate(locks):
    fastener((X,y,z),(-1,0,0),T,f'side_{i}')
for i,(x,z) in enumerate(itertools.product((-7,7),(-72,72))):
    fastener((x,0,z),(0,1,0),YF,f'front_{i}')
for i,(x,z) in enumerate(itertools.product((-7,7),(0,72))):
    fastener((x,D,z),(0,-1,0),T,f'rear_{i}')

full.save(str(OUT/'R1H_fit.step'))
assert len(nuts)==8 and len(screws)==14 and len(locks)==6
report['fasteners']=dict(hex_nuts=8,tab_clearances=8,side_taps=6,pitch_mm=.5,
    tap_pilot_mm=2.5,side_projection_mm=4-2*T,fork_positions_checked=8)
fit=read('R1H_fit',26)
assert report['R1H_fit']['xyz_mm']==[FPW,D,FPH]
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
# Remove six cover screws first. All nuts stay on the frame.
stationary=nuts+screws[6:]+[controls]
report['hardware_insertion_mm3']={}
for dx in (80,30,10,2,.5,0):
    moving=door.translate((dx,0,0))
    report['hardware_insertion_mm3'][dx]=max([0]+[overlap(moving,p) for p in stationary
                                      if near(moving.BoundingBox(),p.BoundingBox())])
area=27*(17*4+math.pi*4)
report['vents_per_face']=dict(count=27,open_mm2=round(area,2),increase_pct=round(100*(area/1442.469-1),1))

# Screening only. Actual tooling and interpretation of bend-edge datum require DFM.
def q(v): return round(v,3)
vent_outer=min(X-7.25-2,seat-5.75-2)
pilot_outer=X-7-3.3/2
report['dfm_mm']={
    'thickness':T, 'inside_R':R, 'outside_R':RO,
    'full_width_relief_past_tangent':q(relief_depth-relief_w/2-RO),
    'relief_tip_past_tangent':q(relief_depth-RO),
    'relief_to_long_bend_tangent':q(Z-RO-72-tab_half-relief_w),
    'vent_web':2.5, 'vent_to_outside':q(vent_outer),
    'vent_to_tangent':q(vent_outer-RO),
    'tab_clearance_to_outside':q(pilot_outer), 'tab_clearance_to_tangent':q(pilot_outer-RO),
    'nut_body_to_tangent':q(X-RO-7-5.5/math.sqrt(3)),
    'return_outer_leg':q(Z-83), 'return_straight_leg':q(Z-83-RO),
    'countersink_residual':q(T-1.25),
    'end_float_nominal':q(YB-YF-door.BoundingBox().ylen),
}
assert relief_w>T and relief_depth-relief_w/2-RO>=T
# Verify the full-width slot and semicircular end in the reimported frame.
verified=0
for sign,end,rows in [(-1,YF,(-72,72)),(1,YB,(0,72))]:
    for row,side in itertools.product(rows,(-1,1)):
        z=row+side*(tab_half+relief_w/2)
        rad=relief_w/2
        mid=end-sign*(relief_depth-rad)
        # Edge at the deepest point and two points on the straight flanks.
        for depth,offset in ((relief_depth,0),(RO,rad),(RO,-rad)):
            v=cq.Vertex.makeVertex(-X+T/2,end-sign*depth,z+offset)
            assert base.distance(v)<1e-5
        check=box(-X+.1,-X+T-.1,*sorted((end,mid)),z-rad+.01,z+rad-.01)
        assert overlap(base,check)==0
        verified+=1
report['verified_reliefs']=verified
assert verified==8

for name,objects in [('assembled',parts+screws+nuts),('insertion',[base,door.translate((35,0,0)),f,r]+stationary[:-1]),
                     ('exploded',[base,door.translate((110,0,0)),f.translate((0,-55,0)),r.translate((0,55,0))])]:
    path=OUT/(name+'.stl')
    assert cq.Compound.makeCompound(objects).exportStl(str(path),tolerance=.1,angularTolerance=.3,ascii=False)
    data=path.read_bytes()
    assert 84+50*struct.unpack_from('<I',data,80)[0]==len(data)<10000000
(OUT/'validation.json').write_text(json.dumps(report,indent=2))
print(report)
if (OUT/'RFQ.txt').exists():
    with zipfile.ZipFile(OUT/'R1H_RFQ.zip','w',zipfile.ZIP_DEFLATED) as z:
        for file in [*(n+'.step' for n in names),'R1H.step','RFQ.txt','BOM.csv','validation.json']:
            z.write(OUT/file,file)
