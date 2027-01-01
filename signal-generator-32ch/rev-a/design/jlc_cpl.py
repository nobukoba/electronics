"""Convert KiCad origins into SG32 JLCPCB preview coordinates, top side only."""
import csv,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
bom={r:line['LCSC Part #'] for line in csv.DictReader(open('assembly/BOM-A-DRAFT.csv')) for r in line['Designator'].split(',')}
# JLC model zero orientation relative to KiCad, based on QUOTE-03 pin-1 marks.
adjust={'U4':'C398365','U5':'C398365','U6':'C398365','U3':'C2803050','U7':'C6164','U8':'C81461','U9':'C81461','D1':'C7519'}
rows=list(csv.DictReader(open('assembly/CPL-A-DRAFT.csv')))
assert len(rows)==len(bom)==126 and {r['Designator'] for r in rows}==bom.keys()
for row in rows:
    ref=row['Designator']
    assert row['Layer']=='Top'
    if ref in adjust:
        assert bom[ref]==adjust[ref]
        row['Rotation']=(int(row['Rotation'])-90)%360
    if ref=='U10':
        assert bom[ref]=='C23380830'
        row['Rotation']=180
    if ref=='J1':
        assert bom[ref]=='C17320603'
        # Midpoint of four PTH rows. Verify model anchor and rotation on first supply.
        row['Mid Y']=round(float(row['Mid Y'])+0.9525,4)
    if ref=='J3':
        assert bom[ref]=='C3096093'
        # Centre of the three-pad bounding box, not the plastic body centre.
        row['Mid X']=round(float(row['Mid X'])-2.1,4)
        row['Mid Y']=round(float(row['Mid Y'])-3.5,4)
with open('assembly/CPL-JLC-DRAFT.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

# Paired files for hand-fitting only J1 after contract assembly.
for src,dst in [('BOM-A-DRAFT','BOM-without-J1'),('CPL-JLC-DRAFT','CPL-without-J1')]:
    with open('assembly/'+src+'.csv',newline='') as inp:
        records=list(csv.reader(inp))
    keep=[records[0]]+[r for r in records[1:] if r[records[0].index('Designator')]!='J1']
    assert len(keep)==len(records)-1
    with open('assembly/'+dst+'.csv','w',newline='') as out:
        csv.writer(out).writerows(keep)
