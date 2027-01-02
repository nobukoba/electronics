"""Check exported SG32 via contact geometry. Run with gerbonara and shapely 2."""
import sys,zipfile,collections
from gerbonara import GerberFile,ExcellonFile
from gerbonara.graphic_objects import Line,Flash,Region,Arc
from shapely import STRtree,LineString,Point,Polygon
z=zipfile.ZipFile(sys.argv[1])
def read(ext):
    name,=[n for n in z.namelist() if n.endswith(ext)]
    f=ExcellonFile if name.endswith('.drl') else GerberFile
    return f.from_string(z.read(name).decode()).objects
vias={(o.x,o.y):[] for o in read('sg32-PTH.drl') if isinstance(o,Flash) and o.aperture.diameter==.2}
assert len(vias)==394
assert len([n for n in z.namelist() if n.endswith('.drl')])==1
holes={(26.61,65.72):.325,(32.39,65.72):.325,(18.33,6.5):1.15,(71.67,6.5):1.15,
       **{(x,y):1.1 for x in (4,86) for y in (4,68)}}
profile=read('.gm1')
assert len(profile)==20 and all(isinstance(o,Line) for o in profile[:4])
for i,((x,y),r) in enumerate(sorted(holes.items())):
    for arc,sign in zip(profile[4+2*i:6+2*i],(1,-1)):
        assert isinstance(arc,Arc) and not arc.clockwise
        assert all(abs(u-v)<1e-6 for u,v in zip((arc.x1,arc.y1,arc.x2,arc.y2,arc.cx,arc.cy),(x+sign*r,y,x-sign*r,y,-sign*r,0)))
drills=read('sg32-PTH.drl')
assert len(drills)==469
assert sum(isinstance(o,Line) and o.aperture.diameter==.62 for o in drills)==4
j1={(round(f.x,4),round(f.y,4)) for f in drills if isinstance(f,Flash) and abs(f.aperture.diameter-.9)<1e-6}
expected={(round(65.955-i*1.27,4),round(10.31-(i%2)*1.905-row*3.81,4)) for i in range(34) for row in (0,1)}
assert j1==expected and len(j1)==68, j1^expected
print('KEL: all 68 plated 0.90 mm holes match the drawing')
print('8 round NPTH profiles and 469 plated features')
for ext in ['.gtl','.g1','.g2','.g3','.g4','.gbl']:
    objects=read(ext)
    clear=[o for o in objects if not o.polarity_dark]
    if clear:
        # Q20 moves both L4 vias away from the exposed pad. One merged antipad separates.
        n=264 if sys.argv[1].endswith('QUOTE-20.zip') else 263
        assert ext in ('.g1','.g2','.g4') and len(clear)==n
        assert objects[0].polarity_dark and objects[1:n+1]==clear
        assert all(isinstance(o,Region) for o in objects[:n+1])
        assert all(isinstance(o,Flash) and o.polarity_dark for o in objects[n+1:])
    lands={(o.x,o.y) for o in objects if isinstance(o,Flash) and ('.AperFunction',('ViaPad',)) in o.aperture.attrs and o.aperture.diameter in (.4,.41)}
    assert lands==vias.keys(),ext
    widths=[o.aperture.diameter for o in objects if isinstance(o,Line)]
    if widths:
        assert min(widths)>=.105
        print(ext,'min trace width mm',min(widths))
    if ext in ('.gtl','.gbl'):
        mask=read('.gts' if ext=='.gtl' else '.gbs')
        pads={(o.x,o.y):o for o in objects if isinstance(o,Flash)}
        assert all(isinstance(o,Flash) for o in mask)
        opened={(o.x,o.y) for o in mask}
        assert not opened.intersection(vias)
        for o in mask:
            xy=o.x,o.y
            if xy in holes:continue
            pad=pads[xy]
            for sign,edge,ref in zip((-1,1),o.bounding_box(),pad.bounding_box()):
                assert min(sign*(a-b) for a,b in zip(edge,ref))>=-1e-6,xy
                assert max(abs(a-b) for a,b in zip(edge,ref))<=.05001,(xy,edge,ref)
        print(ext,'mask flashes checked',len(mask))
    # Count a layer only for a trace crossing the drill centre or a filled plane.
    lines=STRtree([LineString([(o.x1,o.y1),(o.x2,o.y2)]) for o in objects if isinstance(o,Line)])
    planes=[Polygon(o.outline).buffer(0) for o in objects if isinstance(o,Region)]
    if clear:
        from shapely.ops import unary_union
        planes=[planes[0].difference(unary_union(planes[1:]))]
    if ext in ('.g1','.g2','.g4'):
        # Solid reference planes. Measure outside lands separately from returns.
        assert len(planes)==1
        plane=planes[0]
        ret=Point(26.14,63.65)
        assert (ret.x,ret.y) in vias and plane.contains(ret)
        print(ext,'USB GND via edge to cutout',round(plane.boundary.distance(ret)-.205,6))
        assert plane.boundary.distance(ret)-.205>=.15
        armret=Point(66.1,48.0)
        assert (65.85,48.9) in vias and (armret.x,armret.y) in vias and plane.contains(armret)
        print(ext,'R14 GND via edge to cutout',round(plane.boundary.distance(armret)-.205,6))
        assert plane.boundary.distance(armret)-.205>=.15
        distances=[plane.distance(Point(xy))-.205 for xy in vias if not plane.contains(Point(xy))]
        print(ext,len(distances),'isolated via lands, min antipad clearance',round(min(distances),6))
        assert len(distances)==214 and min(distances)>=.215
    # Bounding rectangles overestimate copper, making this a conservative lower bound.
    from shapely import box
    copper=planes+[(LineString([(o.x1,o.y1),(o.x2,o.y2)]).buffer(o.aperture.diameter/2*1.00008,quad_segs=64) if isinstance(o,Line) else box(*o.bounding_box()[0],*o.bounding_box()[1])) for o in objects if not isinstance(o,Region)]
    index=STRtree(copper)
    clearance=min(copper[index.nearest(Point(xy))].distance(Point(xy))-r for xy,r in holes.items())
    print(ext,'NPTH copper lower bound mm',round(clearance,6))
    assert clearance>=.2
    for xy in vias:
        pt=Point(xy)
        if len(lines.query(pt,predicate="dwithin",distance=.00001)) or any(g.contains(pt) for g in planes):
            vias[xy].append(ext)
print('connected layer counts',collections.Counter(map(len,vias.values())))
suspect=[(xy,l) for xy,l in vias.items() if len(l)<2]
print('review',suspect[:15])
assert not suspect
