"""Budget assumptions in USD. Run with Python 3. No orders or live quotes."""
from pathlib import Path
import csv

yen = 150
with Path(__file__).with_name('prices-A.csv').open() as f:
    items=list(csv.DictReader(f))
subtotal=sum(float(r['Extended USD']) for r in items)
count=len(items)
# feeder count, PCB lot, fixture, shipping, other lot charges, components,
# housing pair, cell and hardware. Covers 2 to 4 assembled panels.
scenarios = {
    "low": (count,10,0,15,5,subtotal,3,1),
    "target": (count,18,16.42,25,8,subtotal+1,4,1.5),
    "high": (count,25,16.42,35,10,subtotal+3,7,2),
}
cols = ['scenario','panels','units','fixed_usd','variable_usd_per_unit','total_jpy','unit_jpy']
rows = []
for scenario,(feeders,pcb,fixture,ship,other,parts,case,hardware) in scenarios.items():
    fixed=51.12+16.42+feeders*1.53+pcb+fixture+ship+other
    variable=parts+case+hardware+45*.0016+5*.0164
    for panels in (2,3,4):
        n=panels*6
        total=yen*(fixed+n*variable)
        rows.append([scenario,panels,n,round(fixed,2),round(variable,2),round(total),round(total/n)])
with Path(__file__).with_name('budget.csv').open('w',newline='') as f:
    csv.writer(f,lineterminator='\n').writerows([cols]+rows)
