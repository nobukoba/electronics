from pathlib import Path
p=Path(__file__).with_name('y3_supply.py')
exec(p.read_text().split('with (base')[0])
rows=[('R11','0603WAF2700T5E','C22966'),('Cb','CL10C100JB8NNNC','C1634'),('Cb-option','CL10C120JB8NNNC','C38523'),('J1','BWSMA-KE-P001','C496550')]
with (base.parent/'Y4/stock.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(next(csv.reader((base/'supply.csv').open())))
    for ref,mpn,k in rows:
        w.writerow(fetch([ref,1,'','',mpn,k,'https://jlcpcb.com/partdetail/'+k]))
