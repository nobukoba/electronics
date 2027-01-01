"""Re-encode three reference planes. Preserve the original Q18 board and flash list."""
from pathlib import Path
import hashlib, zipfile
from gerbonara import GerberFile
from gerbonara.graphic_objects import Region,Flash
from shapely import Polygon
from shapely.ops import unary_union

def contour(r):
    pts=list(r.coords)
    assert pts[0]==pts[-1]
    return 'G36*\n'+''.join(f'X{round(x*1e6)}Y{round(y*1e6)}D0{1 if i else 2}*\n' for i,(x,y) in enumerate(pts))+'G37*\n'

def normalize(data):
    s=data.decode('ascii').replace('\r','')
    assert s.count('G36*')==s.count('G37*')==1
    head,body=s.split('G04 APERTURE END LIST*\n')
    pads,zone=body.split('%TA.AperFunction,Conductor*%\n')
    old=GerberFile.from_string(s).objects
    assert len(old)==470 and all(isinstance(f,Flash) and f.polarity_dark for f in old[:-1])
    assert isinstance(old[-1],Region) and old[-1].polarity_dark
    copper=Polygon(old[-1].outline).buffer(0)
    assert copper.is_valid and copper.geom_type=='Polygon'
    # Paint the positive plane first, subtract its cutouts and then flash
    # every pad including those inside cutouts, exactly as on the source.
    result=(head+'G04 APERTURE END LIST*\nD10*\n%TA.AperFunction,Conductor*%\n'
            +contour(copper.exterior)+'%LPC*%\n'+''.join(map(contour,copper.interiors))
            +'%LPD*%\n%TD.AperFunction*%\n'+pads+'M02*\n')
    new=GerberFile.from_string(result).objects
    n=1+len(copper.interiors)
    assert len(new)==n+469 and new[0].polarity_dark
    assert all(isinstance(o,Region) and not o.polarity_dark for o in new[1:n])
    assert all(isinstance(f,Flash) and f.polarity_dark for f in new[n:])
    def flashes(a):return [(o.x,o.y,o.bounding_box(),o.aperture.attrs) for o in a]
    assert flashes(new[n:])==flashes(old[:-1])
    reread=Polygon(new[0].outline).difference(unary_union([Polygon(o.outline) for o in new[1:n]]))
    delta=copper.symmetric_difference(reread).area
    print(n-1,'cutouts, delta mm2',delta)
    assert delta<1e-9
    return result.encode('ascii')

if __name__=='__main__':
    src=Path('jlcpcba/SG32-RevA-QUOTE-18.zip')
    dst=src.with_name(src.name.replace('18.zip','19.zip'))
    h=src.with_suffix('.sha256').read_text().splitlines()
    assert hashlib.sha256(src.read_bytes()).hexdigest()==h[0].split()[0]
    with zipfile.ZipFile(src) as z:
        files={k:normalize(z.read(k)) if k.endswith(('.g1','.g2','.g4')) else z.read(k) for k in z.namelist()}
    if dst.exists():
        with zipfile.ZipFile(dst) as z:assert files=={n:z.read(n) for n in z.namelist()}
    else:
        with zipfile.ZipFile(dst,'x',zipfile.ZIP_DEFLATED) as z:
            for name,data in files.items():z.writestr(name,data)
    with zipfile.ZipFile(dst) as z:assert z.testzip() is None and len(z.namelist())==12
    h[0]=hashlib.sha256(dst.read_bytes()).hexdigest()+'  '+dst.as_posix()
    dst.with_suffix('.sha256').write_text('\n'.join(h)+'\n')
