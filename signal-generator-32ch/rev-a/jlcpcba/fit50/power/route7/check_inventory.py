import csv,re
from decimal import Decimal
def read(f):
 with open(f,encoding="utf-8-sig",newline="") as g:return list(csv.DictReader(g))
bom=read('BOM-without-J1.csv')
stock=read('inventory.csv')
parts={s['jlcpcb_part']:s for s in stock}
assert len(parts)==len(bom)==len(stock)==38
assert set(parts)=={r['LCSC Part #'] for r in bom}
allrefs=[]
for r in bom:
 s=parts[r['LCSC Part #']]
 refs=re.split(r'[, ]+',r['Designator'].strip())
 assert s['first_reference'] in refs
 assert 2*len(refs)<=int(s['quote_qty'])<=int(s['public_inventory']),s
 allrefs+=refs
assert len(set(allrefs))==len(allrefs)==136
assert set(allrefs)=={r['Designator'] for r in read('CPL-FIT50.csv')}
print(len(parts),len(allrefs),sum(Decimal(r['extended_cost_jpy']) for r in stock))
