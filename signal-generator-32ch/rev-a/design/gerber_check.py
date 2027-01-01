"""Check exported SG32 via contact geometry. Run with gerbonara and shapely 2."""
import sys,zipfile,collections
from gerbonara import GerberFile,ExcellonFile
from gerbonara.graphic_objects import Line,Flash,Region
from shapely import STRtree,LineString,Point,Polygon
z=zipfile.ZipFile(sys.argv[1])
def read(ext):
    name,=[n for n in z.namelist() if n.endswith(ext)]
    f=ExcellonFile if name.endswith('.drl') else GerberFile
    return f.from_string(z.read(name).decode()).objects
vias={(o.x,o.y):[] for o in read('sg32-PTH.drl') if isinstance(o,Flash) and o.aperture.diameter==.2}
assert len(vias)==384
assert len(read('NPTH.drl'))==8
for ext in ['.gtl','.g1','.g2','.g3','.g4','.gbl']:
    objects=read(ext)
    assert all(o.polarity_dark for o in objects)
    lands={(o.x,o.y) for o in objects if isinstance(o,Flash) and ('.AperFunction',('ViaPad',)) in o.aperture.attrs and o.aperture.diameter==.4}
    assert lands==vias.keys(),ext
    # Count a layer only for a trace crossing the drill centre or a filled plane.
    lines=STRtree([LineString([(o.x1,o.y1),(o.x2,o.y2)]) for o in objects if isinstance(o,Line)])
    planes=[Polygon(o.outline).buffer(0) for o in objects if isinstance(o,Region)]
    for xy in vias:
        pt=Point(xy)
        if len(lines.query(pt,predicate="dwithin",distance=.00001)) or any(g.contains(pt) for g in planes):
            vias[xy].append(ext)
print('connected layer counts',collections.Counter(map(len,vias.values())))
suspect=[(xy,l) for xy,l in vias.items() if len(l)<2]
print('review',suspect[:15])
assert not suspect
