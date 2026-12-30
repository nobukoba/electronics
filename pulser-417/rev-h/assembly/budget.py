import csv
from pathlib import Path
root=Path(__file__).resolve().parent
def read(n):
    with (root/n).open() as f: return list(csv.DictReader(f))
items=read('prices-H.csv')
assert {r['LCSC']:int(r['Qty']) for r in items}=={r['LCSC']:int(r['Qty']) for r in read('parts-H.csv')}
parts=sum(float(r['Extended USD']) for r in items)
yen=150
# Rev A central scenario retained for comparison. Unquoted allowances in USD.
fixed=51.12+16.42+len(items)*1.53+18+16.42+25+8
pcba=parts+1+53*.0016
case=4 # base and lid
hardware=1.50
lead=0
with (root/'budget.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['units','PCBA_plus_lot_JPY','common_plus_case_hardware_JPY','SMA_JPY','LEMO_JPY'])
    for n in (12,18,24):
        board=(fixed/n+pcba)*yen
        common=board+(case+hardware+lead)*yen
        out.writerow([n,round(board),round(common),round(common+(.4042+1.53/n)*yen),round(common+16.662*yen)])
