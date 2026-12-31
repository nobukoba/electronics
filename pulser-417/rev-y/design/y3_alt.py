from pathlib import Path
p=Path(__file__).with_name('y3_supply.py')
exec(p.read_text().split('with (base')[0])
with (base/'alt-stock.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(next(csv.reader((base/'supply.csv').open())))
    w.writerow(fetch(['R13',1,'18R','UNI-ROYAL','0402WGF180JTCE','C25084','https://jlcpcb.com/partdetail/C25084']))
