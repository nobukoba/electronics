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
# Main shell (left vertical web + full top/bottom + front/rear return flanges)
yl=YF+RO; yr=YB-RO; zl=-Z+RO; zh=Z-RO
main=[box(-X,-X+T,yl,yr,zl,zh)]
for s in (-1,1):
    zc=s*(Z-RO)
    main.append(bend_y(-X+RO,zc,yl,yr,-1,s))
    a,b=sorted((s*Z,s*(Z-T)))
    main.append(box(-X+RO,X-.2,yl,yr,a,b))
for s,cy in [(-1,yl),(1,yr)]:
    main.append(bend_z(-X+RO,cy,-90,90,-1,s))
    a,b=sorted((cy+s*RO,cy+s*R))
    main.append(box(-X+RO,-4.,a,b,-90,90))
main=fuse(main)
tools=[]
ys=(28,85,145,205,230)
for z in [-Z,Z]:
    for x in (-7.0,0.0):
        for y in (27,57,87,117,147,177,207,230):
            tools.append(slot_z(x,y,z-2,z+2,L=21))
    for y in ys:
        tools.extend([drill(9.5,y,z,'z'),csink((9.5,y,z),(0,0,-1 if z>0 else 1))])
for y in (YF+T/2,YB-T/2):
    for z in (-83,83): tools.append(drill(-9.0,y,z,'y',4.25))
for y in (30,210):
    for z in (-65,65):
        tools.extend([drill(-X,y,z,'x'),csink((-X,y,z),(1,0,0))])
main=cut(main,tools)
# Removable right cover: turned inward top and bottom flanges and mounting tabs
zcov=Z-T-.2; zc=zcov-RO
cover=[box(X-T,X,yl,yr,-zc,zc)]
for s in (-1,1):
    cover.append(bend_y(X-RO,s*zc,yl+.2,yr-.2,1,s))
    a,b=sorted((s*zcov,s*(zcov-T)))
    cover.append(box(3.5,X-RO,yl+.2,yr-.2,a,b))
for s,cy in [(-1,yl),(1,yr)]:
    cover.append(bend_z(X-RO,cy,-90,90,1,s))
    a,b=sorted((cy+s*RO,cy+s*R))
    cover.append(box(4.,X-RO,a,b,-90,90))
cover=fuse(cover)
tools=[]
for z in (-zcov,zcov):
    for y in ys: tools.append(drill(9.5,y,z,'z',4.25))
for y in (YF+T/2,YB-T/2):
    for z in (-83,83): tools.append(drill(9.0,y,z,'y',4.25))
cover=cut(cover,tools)
# Front panel: interchangeable blank, four internal mounting screws plus 2 bin retainers.
front=box(-FPW/2,FPW/2,0,3,-FPH/2,FPH/2)
tools=[]
for x in (-9.0,9.0):
    for z in (-83,83):
        tools.extend([drill(x,1.5,z,'y'),csink((x,0,z),(0,1,0))])
for z in (-105.25,105.25): tools.append(drill(0,1.5,z,'y',6.53))
front=cut(front,tools)
# Rear panel: AMP 82003 p74 recommended cutout. Four mounting holes, rounded guide reliefs.
rear=box(-X+.2,X-.2,YB,D,-Z+.2,Z-.2)
tools=[box(-10.005,10.005,YB-1,D+1,CY-25.72,CY+25.72)]
for s in (-1,1):
    a,b=sorted((CY+s*25.72,CY+s*28.97))
    tools.append(box(-1.65,1.65,YB-1,D+1,a,b))
    tools.append(drill(0,(YB+D)/2,CY+s*28.97,'y',3.3))
    for x in (-5.945,5.945):tools.append(drill(x,(YB+D)/2,CY+s*28.97,'y',3.3))
for x in (-9.0,9.0):
    for z in (-83,83):
        # lower mounting points must stay clear of connector cutout; use z=-94 at rear instead (tab hole updated below)
        pass
# Rear connector cutout extends -91.1..-29.9; mounting tabs at lower z=-83 would conflict.
# Move lower rear panel fasteners to -95, requiring extended end tabs; instead use pair at +83 and pair at z=0.
for x in (-9.0,9.0):
    for z in (0,83): tools.extend([drill(x,(YB+D)/2,z,'y'),csink((x,D,z),(0,-1,0))])
rear=cut(rear,tools)
# add matching rear-tab pilot at Z=0; old -83 pilot is harmless but omit it by filling (before output).
for name,x in [('main',-9.0),('cover',9.0)]:
    s=main if name=='main' else cover
    s=s.fuse(cyl(2.125,T,(x,YB-T,-83),(0,1,0))).clean()
    s=cut(s,[drill(x,YB-T/2,0,'y',4.25)])
    if name=='main': main=s
    else: cover=s
parts={'01_main_frame':main,'02_side_cover':cover,'03_front_panel':front,'04_rear_panel':rear}
a=cq.Assembly(name='NIM_1W_R0_quote')
colors=['#9BA8B3','#D0DBE2','#A7BAC7','#B8C6CE']
report={}
for (name,s),color in zip(parts.items(),colors):
    assert s.isValid() and len(s.Solids())==1,(name,s.isValid(),len(s.Solids()))
    cq.exporters.export(s,str(OUT/(name+'.step')))
    a.add(s,name=name,color=cq.Color(color))
    b=s.BoundingBox(); report[name]={'solids':len(s.Solids()),'size_mm':[round(b.xlen,3),round(b.ylen,3),round(b.zlen,3)],'volume_mm3':round(s.Volume(),2)}
for i,(n,p) in enumerate(parts.items()):
    for m,q in list(parts.items())[i+1:]:
        v=p.intersect(q).Volume()
        assert v<0.01,(n,m,v)
a.save(str(OUT/'NIM_1W_R0_assembly.step'),exportType='STEP',mode='default')
combo=cq.Compound.makeCompound(list(parts.values()))
cq.exporters.export(combo,str(OUT/'assembly_preview.svg'),exportType='SVG',opt={'width':1000,'height':750,'showAxes':False,'showHidden':False,'projectionDir':(1,-1,0.85),'strokeWidth':0.35})
# Re-import the STEP parts to validate translation and topology.
for name in parts:
    p=cq.importers.importStep(str(OUT/(name+'.step'))).val()
    assert p.isValid() and len(p.Solids())==1,name
imp=cq.importers.importStep(str(OUT/'NIM_1W_R0_assembly.step')).val()
assert len(imp.Solids())==4 and imp.isValid()
report['assembly']={'solids':len(imp.Solids()),'interference_mm3':'<0.01 for all pairs','mass_g_approx':round(sum(p.Volume() for p in parts.values())*.00268,1),'open_area_each_top_bottom_mm2':round(16*((21-4.5)*4.5+math.pi*(4.5/2)**2),1)}
(OUT/'validation.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
