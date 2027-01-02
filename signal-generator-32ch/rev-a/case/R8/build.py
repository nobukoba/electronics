"""SG32 case R8, millimetres. Run with FreeCAD's python. Both STL share STEP assembly coordinates."""
import FreeCAD as App, Part, Mesh, MeshPart, os, json
from pathlib import Path
V=App.Vector
root=Path(__file__).resolve().parent
def box(x,y,z,w,d,h):
    return Part.makeBox(w,d,h,V(x-w/2,y-d/2,z))
def bore(x,y,z,r,h):
    return Part.makeCylinder(r,h,V(x,y,z))
def slot(x,y,z,w,h,vertical=False):
    s=box(0,0,z,w-h,h,5)
    for sign in (-1,1):s=s.fuse(bore(sign*(w-h)/2,0,z,h/2,5))
    if vertical:s.rotate(V(),V(0,0,1),90)
    s.translate(V(x,y,0))
    return s
def cut(x,a,b,z0,z1,w):
    return box(x,(a+b)/2,z0,w,b-a,z1-z0)
def solid(s):
    s=s.removeSplitter()
    assert s.isValid() and len(s.Solids)==1 and s.Solids[0].isClosed()
    return s.Solids[0]
split=8.20
base=box(40,32.5,0,80,65,split).cut(box(40,32.5,2.4,76,61,9))
lid=box(40,32.5,split,80,65,30-split).cut(box(40,32.5,5,76,61,22.6))
# Recessed mating shoulders, with a narrow, continuous inner lip.
for cutter in (cut(40,-1,1,6.10,18.35,69.8),cut(15,64.0,66.0,8.20,21.65,12.9),
               cut(32,62.5,66.0,6.75,13.71,13.9)):
    lid=lid.cut(cutter)
    base=base.cut(cutter)
lid=lid.cut(cut(40,-1,3,7.5,15.80,58.91)).cut(cut(15,62.9,66.0,7.5,19.80,9.60))
# USB front is flush with PCB. Extend the hood inwards, stopping above the board.
hood=cut(32,61.25,63.6,9.15,15.7,18).cut(cut(32,61.0,75,8.9,12.11,9.54))
hood=hood.cut(cut(32,62.5,66.0,6.75,13.71,13.9))
lid=lid.fuse(hood)
# Stagger the main seam outside the port recesses. 0.86 + 0.28 + 0.86 across the wall.
def lap(inset,z0,z1,extra):
    w=80-2*inset;d=65-2*inset
    ring=box(40,32.5,z0,w,d,z1-z0).cut(box(40,32.5,z0-1,76-2*extra,61-2*extra,z1-z0+2))
    for x,y,width in ((40,1,72.4),(15,64.0,16.8),(32,64.0,17.9)):
        ring=ring.cut(box(x,y,0,width-2*extra,5,12))
    return ring
base=base.fuse(lap(1.14,7.0,9.1,0))
lid=lid.cut(lap(.86,7,9.45,.28))
# Return beneath the USB recess screens the cavity behind the PCB edge.
base=base.fuse(cut(32,61.4,63.4,2.15,6.25,17))
import math
fasteners=[]
def hexagon(x,y,z,af,h):
    pts=[V(x+af/math.sqrt(3)*math.cos(i*math.pi/3),y+af/math.sqrt(3)*math.sin(i*math.pi/3),z) for i in range(6)]
    return Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,h))
for x,y in ((6.5,6.5),(73.5,6.5),(6.5,58.5),(74,59)):
        tool=bore(x,y,-1,1.25,32)
        base=base.fuse(bore(x,y,2,2.65,4.9)).cut(tool)
        lid=lid.fuse(bore(x,y,8.7,2.65,19.4)).cut(tool)
        base=base.fuse(bore(x,y,2,3.8,2.4)).cut(tool).cut(hexagon(x,y,-1,4.40,3.25))
        lid=lid.cut(Part.makeCone(1.1,2.2,1.1,V(x,y,29)))
        screw=bore(x,y,-.1,1,29).fuse(Part.makeCone(1,2,1,V(x,y,28.9)))
        nut=hexagon(x,y,.65,4,1.6).cut(bore(x,y,0,1,3))
        fasteners.extend([screw,nut])
# Two banks leave the RCNP clear. Intake clear of the feet and perimeter.
for i in range(4):
    for x in (4.6+5.4*i,75.4-5.4*i):
        for y in ((32.5,47.6) if i==3 else (17.4,32.5,47.6)):
            lid=lid.cut(slot(x,y,26,13.3,3.6,True))
for i in range(12):base=base.cut(slot(40+(i-5.5)*5.5,24,-1,18,3.2,True))
base,lid=solid(base),solid(lid)
log=[]
def check(label,a,b):
    vol=a.common(b).Volume
    assert abs(vol)<1e-6,(label,vol)
    log.append(f'{label}: {vol:.7f} mm3')
check('case halves',lid,base)
for z in (.1,.5,.95,1.2,2.0,6.0,20.0):
    high=lid.copy();high.translate(V(0,0,z));check(f'cover approach +{z}',base,high)
case=Part.makeCompound([base,lid])
# Clearances include the worst assembled offset relative to case, not process guarantees.
# PCB is registered/centred before tightening. Shim the board to the 8.50 datum.
parts={'KEL':cut(40,-3.60,13.8,8.5,15.5,58.31),
       'DC':cut(15,51.1,65.5,8.5,19.5,9),
       'USB':cut(32,55.15,62.5,8.5,11.81,8.94)}
prior_envelopes={'KEL':cut(40,-4.2,14.4,7.8,16.2,59.71),
           'DC':cut(15,50.5,66.1,7.8,20.2,10.4),
           'USB':cut(32,54.55,63.1,7.9,12.41,10.14)}
board=box(40,32.5,6.9,75,60,1.6)
for x,y in ((6.5,6.5),(73.5,6.5),(6.5,58.5),(74,59)):
        board=board.cut(bore(x,y,5,1.1,5))
        check(f'M2 shaft {x},{y}',bore(x,y,-1,1,33),case)
        check(f'M2 PCB {x},{y}',bore(x,y,-1,1,33),board)
        check(f'nut {x},{y}',hexagon(x,y,-3,4.0,5.25),case)
        check(f'seat {x},{y}',Part.makeCone(1,2,1,V(x,y,28.9)),case)
        check(f'access {x},{y}',bore(x,y,29.9,1.55,20),case)
        check(f'driver {x},{y}',bore(x,y,30,3,20),case)
check('nominal PCB',board,case)
# Separate perimeter from supports. Circumferential PCB size/registration envelope.
perimeter=case.cut(box(40,32.5,4,76,61,20))
check('PCB edge allowance',box(40,32.5,6.55,75.8,60.8,2.4),perimeter)
# Keep the R5 offset budget in the report. Only nominal fit is required for this hand-fit variant.
for name,p in prior_envelopes.items():
    log.append(f'R5 envelope vs R8 resin {name}: {case.common(p).Volume:.5f} mm3')
envelopes=parts
for name,p in envelopes.items():
    check(name+' nominal assembled',p,case)
    # Sweep over full vertical lowering, continuous envelope, no sampled poses.
    bb=p.BoundBox
    sweep=cut((bb.XMin+bb.XMax)/2,bb.YMin,bb.YMax,bb.ZMin,50,bb.XLength)
    check(name+' lowered into base',sweep,base)
    sweep=cut((bb.XMin+bb.XMax)/2,bb.YMin,bb.YMax,-30,bb.ZMax,bb.XLength)
    check(name+' lid lowered',sweep,lid)
# Plug bodies (axis-aligned bounding sweeps, including positional allowance).
# Stops refer to plug shoulders, not the tip of the contacts.
prior_plugs={'KEL ejectors':cut(40,-50,.80,6.35,17.65,69.3),
       'DC grip':cut(15,64.65,110,8.55,21.45,13.4),
       'USB grip':cut(32,62.8,110,6.47,13.99,14.4)}
for name,p in prior_plugs.items():
    log.append(f'R5 envelope vs R8 resin {name}: {case.common(p).Volume:.5f} mm3')
plugs={'KEL ejectors':cut(40,-50,.80,7,17,68),
       'DC grip':cut(15,64.65,110,9.2,20.8,12),
       'USB grip':cut(32,62.8,110,7.18,13.28,13)}
for name,plug in plugs.items():check(name+' sweep',plug,case)
for key,plug in plugs.items():
    log.append(f'{key} swept distance to resin {case.distToShape(plug)[0]:.3f} mm')
check('simultaneous rear plugs',plugs['DC grip'],plugs['USB grip'])
for x in (6.5,74):
    check('rear fastener access',bore(x,58.5,29,3.5,24),plugs['DC grip'])
# USB actual STEP from the KiCad footprint, including shell retention legs.
usbfile=Path(os.environ.get('SG32_USB_STEP','C:/Program Files/KiCad/10.0/share/kicad/3dmodels/Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step'))
if usbfile.exists():
    usb=Part.read(str(usbfile))
    usb.rotate(V(),V(0,0,1),180)
    usb.translate(V(32,58.825,8.5))
    check('KiCad USB STEP',usb,case)
    log.append('USB '+str(usb.BoundBox))
    parts['USB']=usb
    check('USB STEP in base',usb,base)
    for dz in (.1,.5,1,2,4,8):
        raised=lid.copy();raised.translate(V(0,0,dz))
        check(f'USB STEP lid +{dz}',usb,raised)
# Recessed markings remove material only, outside all mating surfaces.
marks=json.loads((root/'marks.json').read_text())
for i,group in enumerate(marks):
    for rings in group:
        def face(r):
            return Part.Face(Part.makePolygon([V(x,y,29.0) if i==0 else V(x,-.2,y) for x,y in r]))
        profile=face(rings[0])
        for r in rings[1:]:profile=profile.cut(face(r))
        tool=profile.extrude(V(0,0,1.2) if i==0 else V(0,1.2,0))
        old=lid.Volume
        lid=lid.cut(tool)
        assert abs(old-lid.Volume-profile.Area*1.0)<.0001
    log.append(f'mark {i}: verified full 1.00 mm engraving; remaining wall {1.4 if i==0 else 1.0} mm')
lid=solid(lid)
case=Part.makeCompound([base,lid])
for n,part in enumerate(fasteners):
    check('hardware '+str(n),part,case)
    check('board vs hardware '+str(n),part,board)
log.append("nominal M2x30 90 deg D4 head Z29.90; nut AF4 Z0.65..2.25; engagement 1.60, tip Z-0.10; fit feet")
for name,s in [('base',base),('lid',lid)]:
    out=root/('SG32-R8-'+name)
    s.exportStep(str(out.with_suffix('.step')))
    reloaded=Part.read(str(out.with_suffix('.step')))
    assert reloaded.isValid() and len(reloaded.Solids)==1 and abs(reloaded.Volume-s.Volume)<.01
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.025,AngularDeflection=.18,Relative=False)
    path=str(out.with_suffix('.stl'));m.write(path)
    m=Mesh.Mesh(path)
    assert m.isSolid() and m.countComponents()==1 and abs(m.Volume-s.Volume)<25
    log.append(f'{name} {s.BoundBox} solid, {s.Volume/1000:.3f} cm3')
# Section through each socket axis. Separate PCB and plug envelope from the plastic.
sections={}
for x,k,g in [(40,'KEL','KEL ejectors'),(15,'DC','DC grip'),(32,'USB','USB grip')]:
    sections[k]={}
    for tag,p in [('base',base),('lid',lid),('pcb',board),('part',parts[k]),('grip',plugs[g])]:
        sections[k][tag]=[[[round(v.y,4),round(v.z,4)] for v in w.discretize(Deflection=.02)] for w in p.slice(V(1,0,0),x)]
(root/'sections.json').write_text(json.dumps(sections,separators=(',',':')))
assembly=Part.makeCompound([base,lid,board,*parts.values(),*fasteners])
assembly.exportStep(str(root/'SG32-R8-review.step'))
assert Part.read(str(root/'SG32-R8-review.step')).isValid()
(root/'checks.txt').write_text('\n'.join(log)+'\n')
print('PASS',len(log),'checks and measurements')
