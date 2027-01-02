"""Back silkscreen, viewed from the back. Use R8's actual engraved logo."""
import json,uuid
from pathlib import Path
import pcbnew as k

def markings():
    groups=json.loads(Path('../../../../case/R8/marks.json').read_text())[0]
    out=['''	(gr_text "By NK & Codex"
		(at 137.5 85.5 0)
		(layer "B.SilkS")
		(uuid "6e15d2d7-0d67-4197-9e12-a5906d466ede")
		(effects
			(font (size 1.4 1.4) (thickness 0.22))
			(justify mirror)
		)
	)
''']
    for i,rings in enumerate(groups):
        poly=k.SHAPE_POLY_SET()
        poly.NewOutline()
        for j,ring in enumerate(rings):
            hole=poly.NewHole() if j else -1
            assert ring[0]==ring[-1]
            for x,y in ring[:-1]:
                poly.Append(round((137.5-(x-40)*.34)*1e6),round((75.1-(y-32.81)*.34)*1e6),0,hole)
        poly.Fracture()
        assert poly.OutlineCount()==1 and poly.HoleCount(0)==0
        path=poly.Outline(0)
        pts=''.join(f' (xy {path.CPoint(n).x/1e6:.6f} {path.CPoint(n).y/1e6:.6f})' for n in range(path.PointCount()))
        uid=uuid.uuid5(uuid.NAMESPACE_URL,'SG32:RCNP:R8:'+str(i))
        out.append(f'\t(gr_poly\n\t\t(pts{pts})\n\t\t(stroke (width 0) (type solid))\n\t\t(fill yes)\n\t\t(layer "B.SilkS")\n\t\t(uuid "{uid}")\n\t)\n')
    return ''.join(out)
