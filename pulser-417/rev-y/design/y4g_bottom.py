"""Derive bottom-only PCBA from the checked 36-placement Y4G set. No CAD edits."""
import csv,copy
from pathlib import Path
from zipfile import ZipFile
import subprocess,sys
src=Path(__file__).resolve().parents[1]/'timing/Y4/gnd'
dst=src/'bottom-only'
dst.mkdir(exist_ok=True)
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))
def write(path,rows):
    with path.open('w',encoding='utf8',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
    assert read(path)==rows
bom=read(src/'Y4G-SMA-BOM.csv')
cpl=read(src/'Y4G-SMA-CPL.csv')
hand={'J1':'C496550','BT1':'C5213768'}
assert {r[0] for r in cpl[1:] if r[3]=='Top'}==set(hand)
assert {r[1]:r[3] for r in bom[1:] if r[1] in hand}==hand
auto=[cpl[0]]+[r for r in cpl[1:] if r[3]=='Bottom']
materials=[bom[0]]+[r for r in bom[1:] if r[1] not in hand]
refs=[ref for r in materials[1:] for ref in r[1].split(',')]
assert len(refs)==len(set(refs))==len(auto)-1==34
assert len(set(r[3] for r in materials[1:]))==24
assert not set(refs)&(set(hand)|{'C9','C14'})
assert set(refs)==set(r[0] for r in auto[1:])
assert len(cpl)-1==len(refs)+len(hand)
write(dst/'Y4G-Bottom-BOM.csv',materials)
write(dst/'Y4G-Bottom-CPL.csv',auto)
write(dst/'hand-parts.csv',[['Ref','Manufacturer','MPN','Part ID','Qty for 5','Mounting'],
    ['BT1','Keystone','3034TR','C5213768','5','Top; keep centre CR2032 negative contact free of solder'],
    ['J1','BAT WIRELESS','BWSMA-KE-P001','C496550','5','Edge; long OUT land on top, shell on both sides']])
with ZipFile(src/'Y4G-SMA-DFM-Gerber.zip') as old:
    omit=[n for n in old.namelist() if n.endswith('.gtp')]
    assert omit==['pulser-417-F_Paste.gtp']
    target=dst/'Y4G-Bottom-Gerber.zip'
    with ZipFile(target,'w') as new:
        for item in old.infolist():
            if item.filename not in omit:new.writestr(copy.copy(item),old.read(item.filename))
    with ZipFile(target) as z:
        assert z.testzip() is None and len(z.namelist())==10
        assert all(z.read(n)==old.read(n) for n in z.namelist())
for args in [[],['--bottom']]:
    subprocess.run([sys.executable,str(Path(__file__).with_name('y4g_jlc.py')),*args],check=True)
assert read(dst/'jlc-check.csv')==read(src/'jlc-check.csv')
print('PASS: bottom only, 34 placements / 24 codes, 87 paste apertures, 2 hand parts')
