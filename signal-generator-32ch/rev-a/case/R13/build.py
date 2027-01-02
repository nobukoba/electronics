"""SG32 case R13, millimetres. Run with FreeCAD's python. Both STL share STEP assembly coordinates."""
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
base=box(40,27.5,0,80,55,split).cut(box(40,27.5,2.4,76,51,9))
lid=box(40,27.5,split,80,55,31.5-split).cut(box(40,27.5,5,76,51,24.1))
# Recessed mating shoulders, with a narrow, continuous inner lip.
for cutter in (cut(40,-1,1,6.10,18.35,69.8),cut(16.2,51.55,56,8.5,21.5,13.0),
               cut(32.4,52.85,56,5.97,14.49,15.4)):
    lid=lid.cut(cutter)
    base=base.cut(cutter)
lid=lid.cut(cut(40,-1,3,7.5,15.80,58.91))
for x,y,w,h,outer,zc,grip in [(16.2,51.5,9.8,19.9,51.55,21.5,13.0),(32.4,51.50,9.74,12.21,52.85,14.49,15.4)]:
    hood=cut(x,50.65,53.8,9.15,zc+2,grip+2.6).cut(cut(x,50.6,56,8.6,h,w))
    hood=hood.cut(cut(x,outer,56,6.55,zc,grip))
    lid=lid.fuse(hood)
lid=lid.cut(cut(32.4,50.6,56,8.6,12.21,9.74))
# Stagger the main seam outside the port recesses. 0.86 + 0.28 + 0.86 across the wall.
def lap(inset,z0,z1,extra):
    w=80-2*inset;d=55-2*inset
    ring=box(40,27.5,z0,w,d,z1-z0).cut(box(40,27.5,z0-1,76-2*extra,51-2*extra,z1-z0+2))
    for x,y,width in ((40,1,72.4),(16.2,54.0,16.0),(32.4,54.0,17.8)):
        ring=ring.cut(box(x,y,0,width-2*extra,5,12))
    return ring
base=base.fuse(lap(1.14,7.0,9.1,0))
lid=lid.cut(lap(.86,7,9.45,.28))
# Return beneath the USB recess screens the cavity behind the PCB edge.
base=base.fuse(cut(32.4,51.4,53.4,2.15,5.97,17.8))
import math
fasteners=[]
def hexagon(x,y,z,af,h):
    pts=[V(x+af/math.sqrt(3)*math.cos(i*math.pi/3),y+af/math.sqrt(3)*math.sin(i*math.pi/3),z) for i in range(6)]
    return Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,h))
for x,y in ((6.5,6.5),(73.5,6.5),(6.5,48.5),(73.5,48.5)):
        tool=bore(x,y,-1,1.25,34)
        # Conical roots leave the 5.30 mm lower seats unchanged.
        foot=bore(x,y,2,3.55,2.55).fuse(Part.makeCone(3.55,2.65,1.55,V(x,y,4.55))).fuse(bore(x,y,6.10,2.65,.80))
        base=base.fuse(foot).cut(tool).cut(hexagon(x,y,-1,4.30,5.20))
        post=bore(x,y,8.70,2.40,3.30).fuse(Part.makeCone(2.40,2.65,2,V(x,y,12))).fuse(bore(x,y,14,2.65,11.6)).fuse(Part.makeCone(2.65,3.55,3.5,V(x,y,25.6)))
        lid=lid.fuse(post).cut(tool).cut(Part.makeCone(1,2.75,1.75,V(x,y,30)))
        screw=bore(x,y,1,1,29).fuse(Part.makeCone(1,2,1,V(x,y,30)))
        screw=screw.cut(box(x,y,30.68,2.3,.38,.6).fuse(box(x,y,30.68,.38,2.3,.6)))
        nut=hexagon(x,y,2.6,4,1.6).cut(bore(x,y,2,1,3))
        fasteners.extend([screw,nut])
# Narrow racetrack vents. Measure the material removed from each 2.4 mm skin.
vent_log=[]
def ventilate(part,centers,z,name):
    volume=part.Volume
    area=0
    for x,y,length in centers:
        part=part.cut(slot(x,y,z,length,2.4,True))
        area+=2.4*(length-2.4)+math.pi*1.2**2
    assert abs((volume-part.Volume)/2.4-area)<.001
    vent_log.append(f'{name} {len(centers)} vents, {area:.3f} mm2, {area/44:.2f}%')
    return part
top=[]
for i in range(6):
    for x in (4.6+3.9*i,75.4-3.9*i):
        top.append((x,27.5,9.2))
        length=9.2 if i<2 else 11.2
        top.append((x,33.6+length/2,length))
        if i<4:top.append((x,21.4-length/2,length))
bottom=[(40+(i-5.5)*5.0,y,13.5) for y in (19,36) for i in range(12)]
lid=ventilate(lid,top,27.8,'lid')
base=ventilate(base,bottom,-1,'base')

base,lid=solid(base),solid(lid)
log=vent_log.copy()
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
       'DC':cut(16.2,37.1,51.5,8.5,19.5,9),
       'USB':cut(32.4,44.15,51.50,8.5,11.81,8.94)}
prior_envelopes={'KEL':cut(40,-4.2,14.4,7.8,16.2,59.71),
           'DC':cut(16.2,36.5,52.1,7.8,20.2,10.4),
           'USB':cut(32.4,43.55,52.1,7.9,12.41,10.14)}
board=box(40,27.5,6.9,75,50,1.6)
for x,y in ((6.5,6.5),(73.5,6.5),(6.5,48.5),(73.5,48.5)):
        board=board.cut(bore(x,y,5,1.1,5))
        check(f'M2 shaft {x},{y}',bore(x,y,-1,1,33),case)
        check(f'M2 PCB {x},{y}',bore(x,y,-1,1,33),board)
        check(f'nut {x},{y}',hexagon(x,y,-3,4.0,7.20),case)
        check(f'seat {x},{y}',Part.makeCone(1,2,1,V(x,y,30)),case)
        check(f'access {x},{y}',bore(x,y,31,1.55,20),case)
        check(f'driver {x},{y}',bore(x,y,31.5,3,20),case)
check('nominal PCB',board,case)
# Separate perimeter from supports. Circumferential PCB size/registration envelope.
perimeter=case.cut(box(40,27.5,4,76,51,20))
check('PCB edge allowance',box(40,27.5,6.55,75.8,50.8,2.4),perimeter)
# Keep the R5 offset budget in the report. Only nominal fit is required for this hand-fit variant.
for name,p in prior_envelopes.items():
    log.append(f'R5 envelope vs R13 resin {name}: {case.common(p).Volume:.5f} mm3')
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
       'DC grip':cut(16.2,52.0,110,8.55,21.45,13.4),
       'USB grip':cut(32.4,53.35,110,6.47,13.99,14.4)}
for name,p in prior_plugs.items():
    log.append(f'R5 envelope vs R13 resin {name}: {case.common(p).Volume:.5f} mm3')
plugs={'KEL ejectors':cut(40,-50,.80,7,17,68),
       'DC grip':cut(16.2,52.0,110,9.2,20.8,12),
       'USB grip':cut(32.4,53.35,110,6.47,13.99,14.4)}
# Free insertion paths from the receptacle faces to the assumed shoulders.
for name,stem in [('USB',cut(32.4,51.50,53.35,9.0,11.46,8.4)),
                  ('DC',Part.makeCylinder(2.75,.5,V(16.2,51.5,15),V(0,1,0)))]:
    check(name+' exposed stem to resin',stem,case)
    check(name+' exposed stem to PCB',stem,board)
    log.append(f'{name} exposed stem gap to PCB {board.distToShape(stem)[0]:.3f} mm')
# Envelope expanded independently by 0.25 mm per axis, straight approach from outside.
for name,part in [('USB shell',cut(32.4,43.9,51.75,8.25,12.06,9.44)),
                  ('DC shell',cut(16.2,36.85,51.75,8.25,19.75,9.50)),
                  ('USB stem',cut(32.4,51.25,53.60,8.75,11.71,8.90)),
                  ('DC stem',cut(16.2,51.25,52.75,12,18,6)),
                  ('USB shoulder',cut(32.4,53.10,110,6.22,14.24,14.9)),
                  ('DC shoulder',cut(16.2,51.75,110,8.95,21.05,12.5))]:
    check(name+' +/-0.25 resin',part,case)
    log.append(f'{name} remaining resin clearance {case.distToShape(part)[0]:.3f} mm')
    if 'shell' not in name:check(name+' +/-0.25 vs PCB',part,board)
# Travel of the plug metal up to its seated position. Jack internals excluded.
for name,sweep in [('DC barrel 9.5 seated 9.0',Part.makeCylinder(2.75,68,V(16.2,42.5,15),V(0,1,0))),
                   ('USB outside mating face',cut(32.4,51.5,110,9,11.46,8.4))]:
    check(name+' insertion vs resin',sweep,case)
    check(name+' insertion vs PCB',sweep,board)
for name,plug in plugs.items():check(name+' sweep',plug,case)
for key,plug in plugs.items():
    log.append(f'{key} swept distance to resin {case.distToShape(plug)[0]:.3f} mm')
for key in ['USB grip','DC grip']:
    g=plugs[key]
    check(key+' board',board,g)
    log.append(key+' board separation '+str(g.distToShape(board)[0]))
log.append('plug separation '+str(plugs['DC grip'].distToShape(plugs['USB grip'])[0]))
wide_usb=cut(32.4,53.10,110,6.22,14.24,14.9)
wide_dc=cut(16.2,51.75,110,8.95,21.05,12.5)
check('rear grips expanded',wide_usb,wide_dc)
log.append(f'expanded plug separation {wide_usb.distToShape(wide_dc)[0]:.3f} mm')
check('simultaneous rear plugs',plugs['DC grip'],plugs['USB grip'])
for x in (6.5,73.5):
    check('rear fastener access',bore(x,48.5,29,3.5,24),plugs['DC grip'])
# USB actual STEP from the KiCad footprint, including shell retention legs.
usbfile=Path(os.environ.get('SG32_USB_STEP','C:/Program Files/KiCad/10.0/share/kicad/3dmodels/Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step'))
assert usbfile.exists()
if usbfile.exists():
    usb=Part.read(str(usbfile))
    usb.rotate(V(),V(0,0,1),180)
    usb.translate(V(32.4,47.825,8.5))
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
            return Part.Face(Part.makePolygon([V(x,y-5,30.5) if i==0 else V(x,-.2,y) for x,y in r]))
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
log.append('M2x30 D4x1 90deg Z1..31 AF4 nut Z2.6..4.2')
for n,part in enumerate(fasteners):
    check(f'hardware vs connectors {n}',part,Part.makeCompound(list(parts.values())))
    if not n%2:check(f'screw/nut {n}',part,fasteners[n+1])
for label,parts3 in [('screws',fasteners[::2]),('nuts',fasteners[1::2])]:
    MeshPart.meshFromShape(Shape=Part.makeCompound(parts3),LinearDeflection=.012,AngularDeflection=.14,Relative=False).write(str(root/(label+'.stl')))
for name,s in [('base',base),('lid',lid)]:
    out=root/('SG32-R13-'+name)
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
for x,k,g in [(40,'KEL','KEL ejectors'),(16.2,'DC','DC grip'),(32.4,'USB','USB grip')]:
    sections[k]={}
    for tag,p in [('base',base),('lid',lid),('pcb',board),('part',parts[k]),('grip',plugs[g])]:
        sections[k][tag]=[[[round(v.y,4),round(v.z,4)] for v in w.discretize(Deflection=.02)] for w in p.slice(V(1,0,0),x)]
(root/'sections.json').write_text(json.dumps(sections,separators=(',',':')))
assembly=Part.makeCompound([base,lid,board,*parts.values(),*fasteners])
assembly.exportStep(str(root/'SG32-R13-review.step'))
assert Part.read(str(root/'SG32-R13-review.step')).isValid()
(root/'checks.txt').write_text('\n'.join(log)+'\n')
print('PASS',len(log),'checks and measurements')
