"""HV01 I.35 R3 only. Python 3.11+, Shapely 2. KiCad 10 metric plot subset."""
import csv
import re
import sys
from pathlib import Path
from zipfile import ZipFile
from shapely import Point, Polygon, LineString, STRtree

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def legend(data):
    check('%FSLAX46Y46*%' in data and '%MOMM*%' in data, 'unknown units')
    apertures, solids, region = {}, [], None
    for line in data.splitlines():
        if line.startswith(('G04 ', '%TF.', '%FS', '%MO')) or line in ('%LPD*%', 'G01*', 'M02*'):
            continue
        if m := re.fullmatch(r'%ADD(\d+)C,([\d.]+)\*%', line):
            apertures[m[1]] = float(m[2])/2
        elif m := re.fullmatch(r'D(\d+)\*', line):
            radius = apertures[m[1]]
        elif line == 'G36*':
            region = []
        elif line == 'G37*':
            solids.append(Polygon(region).buffer(0))
            region = None
        elif m := re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([12])\*', line):
            pt = (int(m[1])/1e6, int(m[2])/1e6)
            if region is not None:
                check(m[3]=='1' or not region, 'multi-contour region')
                region.append(pt)
            elif m[3]=='1':
                check(radius > 0, 'zero width')
                solids.append(LineString([last, pt]).buffer(radius))
            last = pt
        else:
            raise ValueError('unsupported Gerber: '+line)
    check(solids and region is None, 'invalid legend')
    return STRtree(solids)

def plot(path):
    with ZipFile(path) as z:
        data = z.read('HV01-I35-PTH.drl').decode().replace('\r','')
        check('METRIC' in data and 'ViaDrill\nT1C0.300' in data.replace('\r',''), 'unexpected drill tools')
        block = data.split('\nT1\n')[1].split('\nT3\n')[0]
        holes = [Point(float(x), float(y)) for x,y in re.findall(r'^X([-\d.]+)Y([-\d.]+)$', block, re.M)]
        check(len(holes)==len(block.splitlines())>0, 'unknown via format')
        for ext in ('F_Silkscreen.gto','B_Silkscreen.gbo'):
            tree = legend(z.read('HV01-I35-'+ext).decode())
            hits = [p for p in holes if len(tree.query(p, predicate='dwithin', distance=0.15))]
            print(ext, len(holes), 'via holes, overlaps', len(hits), hits[:5])
            check(not hits, 'via under legend')

def assembly(folder):
    def rows(name):
        with (folder/(name+'-with-CT.csv')).open(encoding='utf-8-sig') as f:
            return list(csv.DictReader(f))
    bom, cpl = rows('BOM'), rows('CPL')
    parts = [(ref.strip(), r['LCSC Part #']) for r in bom for ref in r['Designator'].split(',')]
    codes = dict(parts)
    positions = {r['Designator']:r for r in cpl}
    check(len(bom)==45 and len(parts)==len(codes)==len(cpl)==len(positions)==142
          and codes.keys()==positions.keys(), 'BOM/CPL mismatch or duplicate')
    for ref,x,y in [('T1',60.25,-10),('T2',47,-40),('T3',60.25,-20),('T4',60.25,-30)]:
        r = positions[ref]
        ct = ref=='T2'
        check(codes[ref]==('C2990853' if ct else 'C19191684') and r['Layer']=='Bottom'
              and float(r['Rotation'])%360==(270 if ct else 180)
              and r['Mid X']==f'{x:.6f}mm' and r['Mid Y']==f'{y:.6f}mm', ref+' mismatch')
    print('45 BOM rows, 142 placements, T1-T4 OK')

if __name__=='__main__':
    folder = Path(sys.argv[1])
    assembly(folder)
    plot(folder/(sys.argv[2] if len(sys.argv)>2 else 'HV01-I35-R3.zip'))

