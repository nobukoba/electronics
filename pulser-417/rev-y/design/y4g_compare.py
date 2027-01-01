"""Compare the released draft to a clean Y4G regeneration. Run from rev-y."""
import sys,csv,re,os,collections,zipfile
from pathlib import Path
import shapely
root=Path(__file__).resolve().parents[1]
target=Path(sys.argv[1]).resolve()
draft=Path('timing/Y4/gnd/bottom-only')
output=root/draft/'final'
source=root/'design/y4g_jlc.py'
sys.argv=[str(source),'--bottom']
ns={'__file__':str(source)}
exec(source.read_text('utf8').split('holes=[]')[0],ns)
def shapes(z,ext):
    ns['z']=z
    return collections.Counter((n if ext in ('gtl','gbl') else '',kind,shapely.normalize(geom).wkb) for n,kind,geom,ref in ns['layer'](ext))
rows=[]
with zipfile.ZipFile(target/draft/'Y4G-Bottom-Gerber.zip') as new,zipfile.ZipFile(root/draft/'Y4G-Bottom-Gerber.zip') as old:
    assert set(new.namelist())==set(old.namelist()) and len(old.namelist())==10
    for n in old.namelist():
        def clean(z):
            return [s for s in z.read(n).splitlines() if not any(x in s for x in (b'CreationDate',b'KiCad 10.0.9 date',b'G04 Created by',b'TF.CreationDate'))]
        ext=n.split('.')[-1]
        mode='content'
        if clean(old)!=clean(new):
            mode='geometry'
            a,b=shapes(old,ext),shapes(new,ext)
            print(n,len(a),sum((a-b).values()),sum((b-a).values()))
            assert a==b and a
        rows.append([n,mode,'PASS'])
for n in ['Y4G-Bottom-BOM.csv','Y4G-Bottom-CPL.csv','jlc-check.csv','../pulser-417.kicad_sch','../probes.csv','../clearances.csv']:
    assert (target/draft/n).read_bytes()==(root/draft/n).read_bytes(),n
    rows.append([n,'content','PASS'])
with (output/'rebuild.csv').open('w',newline='') as f:
    csv.writer(f,lineterminator='\n').writerows([['file','comparison','result'],*rows])
