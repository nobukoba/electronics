# Snapshot verified KiCad sources, artwork and assembly lists for engineering review.
import csv,shutil,zipfile,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
work=Path(os.environ['Y3_WORK'])
dest=root/'timing/Y4/board'
def read(f):
    with f.open(encoding='utf-8-sig') as source:return list(csv.reader(source))
if os.getenv('Y4_GND')=='1':dest=dest.parent/'gnd'
rows=read(dest/'assembly.csv')
assert len(rows)==37 and all(row[-1]=='True' for row in rows[1:])
assert (work/'pcb/pulser-417.kicad_pcb').read_bytes()==(dest/'pulser-417.kicad_pcb').read_bytes()
assert (work/'schematics/pulser-417.kicad_sch').read_bytes()==(dest/'pulser-417.kicad_sch').read_bytes()
folder=work/'jlcpcba/shared-SMA'
bom,cpl=[folder/('shared-SMA-'+x+'.csv') for x in ['BOM','CPL']]
parts={ref:code for mpn,refs,fp,code in read(bom)[1:] for ref in refs.split(',')}
assert parts=={r[0]:r[1] for r in rows[1:]}
assert parts['U5']=='C132016' and parts['R11']=='C22966' and parts['C16']=='C38523'
assert len(read(cpl))==37
for src,target in [(work/'docs/PP417-Y-KiCad.zip','Y4-KiCad.zip'),(work/'docs/top.png','top.png'),(work/'docs/probes.csv','probes.csv'),(bom,'Y4-SMA-BOM.csv'),(cpl,'Y4-SMA-CPL.csv'),(folder/'shared-SMA-Gerber.zip','Y4-SMA-DFM-Gerber.zip')]:
    if src.suffix=='.zip':
        with zipfile.ZipFile(src) as z:assert z.testzip() is None
    shutil.copy(src,dest/target.replace('Y4-','Y4G-' if os.getenv('Y4_GND')=='1' else 'Y4-'))
