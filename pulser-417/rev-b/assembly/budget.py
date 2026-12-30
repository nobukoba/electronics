import csv
from pathlib import Path
root=Path(__file__).resolve().parent
def read(n):
    with (root/n).open() as f: return list(csv.DictReader(f))
items=read('prices-B.csv')
assert {r['LCSC']:int(r['Qty']) for r in items}=={r['LCSC']:int(r['Qty']) for r in read('parts-B.csv')}
parts=sum(float(r['Extended USD']) for r in items)
yen=150
# Rev A central scenario retained for comparison. Unquoted allowances in USD.
fixed=51.12+16.42+len(items)*1.53+18+16.42+25+8
pcba=parts+1+48*.0016
case=5 # base + lid + one panel
hardware=1.50
lead=2 # prepared U.FL lead, excludes labor
with (root/'budget.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['units','PCBA_plus_lot_JPY','common_plus_case_hardware_lead_JPY','SMA_JPY','LEMO_JPY'])
    for n in (12,18,24):
        board=(fixed/n+pcba)*yen
        common=board+(case+hardware+lead)*yen
        out.writerow([n,round(board),round(common),round(common+1235.60),round(common+2362.40)])
