from pathlib import Path
import csv,zipfile,re,io,datetime,sys
src=Path(sys.argv[1])
root=Path(__file__).resolve().parents[1]
def read(data):return list(csv.reader(io.StringIO(data.decode('utf-8-sig'))))
def get(code,k):
    path=src/(code+'.jlc')

    s=path.read_text(encoding='utf8').replace(chr(92),'')
    if k=='mpn':return re.search('<title>([^|]+)',s)[1].strip()
    return re.search('"'+k+'":"?([^",}]+)',s)[1]
parts={}
# Report maximum consumption per configuration, e.g. R2 and R10 share a code in Dual.
peak={}
byvariant=[]

for path in sorted((root/'packages').glob('*.zip')):
    with zipfile.ZipFile(path) as z:
        bom,cpl=[read(z.read(next(n for n in z.namelist() if n.endswith(k+'.csv')))) for k in ('BOM','CPL')]
        assert sorted(r[0] for r in cpl[1:])==sorted(ref for row in bom[1:] for ref in row[1].split(','))
        counts={}
        for mpn,refs,fp,code in bom[1:]:
            counts[code]=counts.get(code,0)+len(refs.split(','))
            peak[code]=max(peak.get(code,0),counts[code])
            assert get(code,'mpn').lower()==mpn.lower(),(code,get(code,'mpn'),mpn)
            if 'shared-SMA-Standard' in path.name:parts[code]=('standard',refs)
            else:parts.setdefault(code,('option',refs))
        for code,n in sorted(counts.items()):
            num=int(get(code,'canPresaleNumber'))
            loss=int(get(code,'lossNumber'))
            byvariant.append([path.stem,code,n,12*n,loss,num,num-12*n-loss])
with (root/'assembly/supply-12.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('package code per_board mounted_12 listed_loss available balance_after_12_and_listed_loss'.split())
    w.writerows(byvariant)
with (root/'assembly/availability.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('date use refs mpn code mode canPresaleNumber max_mounted_for_12 lossNumber url'.split())
    for code,(use,refs) in sorted(parts.items()):
        v=get(code,'canPresaleNumber')
        mode=get(code,'assemblyMode')
        demand=peak[code]*12
        w.writerow([datetime.date.fromtimestamp((src/(code+".jlc")).stat().st_mtime),use,refs,get(code,'mpn'),code,mode,v,demand,get(code,'lossNumber'),'https://jlcpcb.com/partdetail/'+code])
        if int(v)<100 or mode!='smtWeld' or use=='fast':print(use,code,mode,v,demand)
