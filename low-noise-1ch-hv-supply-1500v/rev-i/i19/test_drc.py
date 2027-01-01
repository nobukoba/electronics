from pathlib import Path
import tempfile, subprocess, json, re, shutil, os, csv, math
from collections import Counter

root = Path(__file__).resolve().parent
cli = os.environ.get('KICAD_CLI') or shutil.which('kicad-cli') or 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
pcb = 'HV01-I19.kicad_pcb'

def run(*args):
    subprocess.run([cli, 'pcb', *args, pcb], cwd=work, check=True, stdout=subprocess.DEVNULL)

def drc():
    run('drc','--refill-zones','--schematic-parity','--format','json','-o','result.json')
    return json.loads((work/'result.json').read_bytes())

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def probes():
    original = (work/pcb).read_text(encoding='utf8')
    cases = iter(['0.34 1.4', '0.6 1.19', '0.35 0.7', '0.61 1.22'])
    changed, n = re.subn(r'drill oval 0\.6 1\.[47]',lambda _: 'drill oval '+next(cases), original)
    require(n == 4,'expected four J1 slots')
    (work/pcb).write_text(changed,encoding='utf8')
    issues = drc()['violations']
    def count(name, level):
        return sum(name in v['description'] and v['severity']==level for v in issues)
    require(count('HV01 plated slot width','error')==1,'0.34 mm not detected')
    require(count('HV01 plated slot ratio','error')==1,'0.6 x 1.19 mm not detected')
    require(count('HV01 DFM slot review','warning')==3,'review boundary')
    require(sum(v['severity']=='error' for v in issues)==2,'unexpected test errors')
    print('Test slots: 2 errors, 3 review warnings OK')

def rows(path):
    with open(path,encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def placement():
    run('export','pos','--format','csv','--units','mm','--side','back','--smd-only','-o','pos.csv')
    pos = rows(work/'pos.csv')
    bom = rows(root/'dfm/BOM.csv')
    cpl = rows(root/'dfm/CPL.csv')
    parts = {r['ref']:r['jlc'] for r in rows(root/'bom.csv') if r['jlc']}
    refs = [k for r in bom for k in r['Designator'].split(',')]
    require(len(bom)==38 and len(parts)==134,'BOM count')
    require(Counter(parts.keys())==Counter(refs)==Counter(r['Ref'] for r in pos)==
            Counter(r['Designator'] for r in cpl),'designators')
    require(all(parts[k]==r['LCSC Part #'] for r in bom for k in r['Designator'].split(',')),'LCSC')
    byref={r['Designator']:r for r in cpl}
    for p in pos:
        ref=p['Ref']
        q=byref[ref]
        correction=180 if ref=='J1' or ref.startswith('D') else 90 if ref in {'U3',*(f'U{i}' for i in range(5,15))} else 0
        require(p['Side']=='bottom' and q['Layer']=='Bottom',ref+' side')
        require((float(q['Rotation'])-float(p['Rot'])-correction)%360==0,ref+' rotation')
        for axis in 'XY':
            expected=float(p['Pos'+axis])-(1.298 if ref=='J1' and axis=='Y' else 0)
            require(abs(expected-float(q['Mid '+axis].removesuffix('mm')))<1e-6,ref+' '+axis)
    print('BOM/CPL: 38 types, 134 placements OK')

def legend(path):
    # Limited to I.19 KiCad metric 4.6, positive circular strokes and single contours.
    from shapely.geometry import LineString, Polygon
    from shapely.ops import unary_union
    lines=path.read_text().splitlines()
    require({'%FSLAX46Y46*%','%MOMM*%','%LPD*%'}.issubset(lines),'Gerber format')
    tools,shapes={},[]
    region=None
    for line in lines:
        if line.startswith(('%TF','G04')) or line in ('%FSLAX46Y46*%','%MOMM*%','%LPD*%','G01*','M02*'):
            continue
        if m:=re.fullmatch(r'%ADD(\d+)C,([\d.]+)\*%',line):
            tools[m[1]]=float(m[2])/2
        elif m:=re.fullmatch(r'D(\d+)\*',line):
            radius=tools[m[1]]
        elif line=='G36*':
            region=[]
        elif line=='G37*':
            shapes.append(Polygon(region))
            region=None
        elif m:=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([12])\*',line):
            xy=(int(m[1])/1e6,int(m[2])/1e6)
            if region is not None:
                require(not region or m[3]=='1','multiple contours')
                region.append(xy)
            elif m[3]=='1':
                shapes.append(LineString([last,xy]).buffer(radius))
            last=xy
        else:
            raise ValueError(line)
    return unary_union(shapes)

def outputs():
    from shapely.geometry import Point
    run('export','drill','--format','excellon','--excellon-separate-th','-o','./')
    run('export','gerbers','--layers','F.Silkscreen,B.Silkscreen','-o','./')
    plated=(work/'HV01-I19-PTH.drl').read_text()
    non=(work/'HV01-I19-NPTH.drl').read_text()
    require('METRIC' in plated and 'NonPlated' in non and non.count('\nX')==6 and 'G85' not in non,'NPTH')
    slots=[]
    vias=[]
    tools={}
    for line in plated.splitlines():
        if m:=re.fullmatch(r'(T\d+)C([\d.]+)',line):
            tools[m[1]]=float(m[2])
        elif line in tools:
            width=tools[line]
        elif line.startswith('X'):
            coords=list(map(float,re.findall(r'[XY](-?[\d.]+)',line)))
            if 'G85' in line:
                x,y,u,v=coords
                slots.append((round((x+u)/2,3),round(-(y+v)/2,3),width,round(width+math.hypot(x-u,y-v),3)))
            elif width==0.3:
                vias.append(Point(*coords))
    require(sorted(slots)==[(x,y,0.6,l) for x in (28.68,37.32) for y,l in ((6.6,1.4),(10.78,1.7))],'G85 slots')
    require(len(vias)==211,'I.19 vias')
    for ext in ('gto','gbo'):
        shape=legend(next(work.glob('*.'+ext)))
        gap=min(shape.distance(p) for p in vias)-0.15
        print(ext,'min silk to via drill edge (mm)',round(gap,4))
        require(gap>0,'silk over via')

with tempfile.TemporaryDirectory() as temp:
    work = Path(temp)
    for path in [*root.glob('HV01-I19.kicad_*'),root/'HV01.kicad_sym',root/'fp-lib-table',root/'sym-lib-table']:
        shutil.copy2(path,work)
    shutil.copytree(root/'HV01.pretty',work/'HV01.pretty')
    report=drc()
    issues=report['violations']
    print(report['kicad_version'],Counter((v['severity'],v['type']) for v in issues))
    require(not report['schematic_parity'] and not report['unconnected_items'],'parity/connectivity')
    require(all(v['severity']=='warning' for v in issues),'errors or exclusions')
    require(sum('HV01 DFM slot review' in v['description'] for v in issues)==4,'slot warnings')
    saved=json.loads((root/'check.json').read_bytes())
    def signature(v):
        return (v['severity'],v['type'],tuple(sorted(item['uuid'] for item in v['items'])))
    require(Counter(map(signature,issues))==Counter(map(signature,saved['violations'])),
            'review changed locations/counts against check.json')
    placement()
    outputs()
    probes()
