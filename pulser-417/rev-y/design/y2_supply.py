from pathlib import Path
import csv,datetime,urllib.request,re,concurrent.futures
base=Path(__file__).resolve().parents[1]/'timing/Y2'
def fetch(row):
    refs,n,value,maker,mpn,code,url=row
    fields=[datetime.date.today(),refs,mpn,code,url,5*int(n)]
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        s=urllib.request.urlopen(req,timeout=18).read().decode().replace(chr(92),'')
        title=re.search('<title>([^|<]+)',s)[1].strip()
        def get(k):
            m=re.search('"'+k+'":"?([^",}]+)',s)
            return m[1] if m else ''
        return fields+[title,title.lower()==mpn.lower(),get('assemblyMode'),get('canPresaleNumber'),get('lossNumber')]
    except Exception as exc:return fields+[str(exc)]
with (base/'parts-Y2-DNP-J1.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))[1:]
for mpn,code in [('BWSMA-KE-P001','C496550'),('BWSMA-KE-P001','C496551'),('EPL.00.250.NTN','C3195418')]:
    rows.append(['J1',1,'','',''+mpn,code,'https://jlcpcb.com/partdetail/'+code])
rows.append(['R13_ALT',1,'','','0402 \u00b11% 8R2','C2906436','https://jlcpcb.com/partdetail/C2906436'])
with (base/'audit/supply.csv').open('w',newline='',encoding='utf8') as f,concurrent.futures.ThreadPoolExecutor(4) as pool:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('date refs mpn code url five_boards title exact mode available loss'.split())
    for job,r in zip(rows,pool.map(fetch,rows)):
        for _ in range(3):
            if len(r)==11 and r[9].isdigit():break
            r=fetch(job)
        w.writerow(r)
