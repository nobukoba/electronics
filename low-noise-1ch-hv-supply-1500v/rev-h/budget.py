"""Incremental planning estimate, 10 units. Uses the Rev G per-unit ledger."""
from pathlib import Path
import csv
p=Path(__file__).resolve().parent
with (p.parent/'rev-g/assembly/cost-10.csv').open(encoding='utf-8-sig') as f:
    g={r[1]:float(r[5]) for r in list(csv.reader(f))[1:] if not r[0].startswith('本人取付')}
assert len(g)==15
def dk(m,part,id):return f'https://www.digikey.jp/ja/products/detail/{m}/{part}/{id}'
adjustments=[
('TPS259470LRPWR',1,234.70,dk('texas-instruments','TPS259470LRPWR',14124014)),
('AD9833BRMZ-REEL7',0,0,''),
('AD835ARZ',0,0,''),
('STM32C011F6P6',1,186.70,dk('stmicroelectronics','STM32C011F6P6',17071366)),
('SN74LVC1G3157DCKR',1,24.00,dk('texas-instruments','SN74LVC1G3157DCKR',562895)),
('TLV9064IPWR',2,185.80,dk('texas-instruments','TLV9064IPWR',8038004)),
('追加受動部品予算',1,200,'仮置き'),
('追加実装予算',1,200,'仮置き')]
h=g.copy()
with (p/'budget.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['項目','G円','H数量','参考単価円','H円','増減円','出典または条件'])
    mods={r[0] for r in adjustments}
    for n,v in g.items():
        if n not in mods:w.writerow([n,round(v,2),'同じ','',round(v,2),0,'Rev G'])
    for n,q,u,url in adjustments:
        old=g.get(n,0)
        h[n]=q*u
        w.writerow([n,round(old,2),q,u,h[n],round(h[n]-old,2),url])
    omit=['3590S-2-103L','B66311G0000X187','B66206B1110T001']
    for label,remove in [('LEMO除外小計',[]),('基板側小計',omit)]:
        a,b=[sum(v for k,v in z.items() if k not in remove) for z in (g,h)]
        w.writerow([label,round(a,2),'','',round(b,2),round(b-a,2),'未見積費用別'])
        print(label,a,b,b-a)
    print('floor',a-g['AD835ARZ']-g['AD9833BRMZ-REEL7']-g['OPA564AIDWD']-g['TPS259470LRPWR']+234.70)
    print('original eFuse',b+g['TPS259470LRPWR']-234.7)

