# Cross-check proposed SMA placements against locally regenerated Y2 files only.
import os,csv,sys,zipfile
from pathlib import Path
work=Path(os.environ['Y2_WORK'])
sys.path.insert(0,str(work/'design'))
from orders import ROOT,export,read
assert ROOT==work
export(work,'shared-SMA','sma')
export(work,'shared-LEMO','lemo')
dst=Path(__file__).resolve().parents[1]/'timing/Y2/audit'
folder=work/'jlcpcba/shared-SMA'
bom=read(folder/'shared-SMA-BOM.csv')
cpl=read(folder/'shared-SMA-CPL.csv')
with (dst/'supply.csv').open(encoding='utf8') as f:
    stock={r['code']:r for r in csv.DictReader(f)}
refs={ref:(code,mpn) for mpn,rs,fp,code in bom[1:] for ref in rs.split(',')}
assert len(refs)==31 and 'R13' in refs and refs['J1'][0]=='C496550'
with zipfile.ZipFile(work/'gerber/PP417-Y-single-DRAFT.zip') as z:
    for ext in ['gtl','gbl']:
        layer=z.read(next(k for k in z.namelist() if k.endswith(ext)))
        assert b'%TO.N,SHIELD*%' in layer and b'G36*' in layer and len(layer)>20000
with (dst/'assembly.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('ref proposed_code checked_code alt side X Y rotation assembly available minimum_5_including_loss sufficient'.split())
    for ref,x,y,side,angle in cpl[1:]:
        code,mpn=refs[ref]
        for k in ([code,'C2906436'] if ref=='R13' else [code]):
            r=stock[k]
            assert r['exact']=='True' and (r['mpn']==mpn or k=='C2906436'),ref
            demand=int(r['five_boards'])+int(r['loss'])
            w.writerow([ref,code,k,code!=k,side,x,y,angle,r['mode'],r['available'],demand,int(r['available'])>=demand])
