from pathlib import Path
import csv,zipfile,re,io,datetime,sys
src=Path(sys.argv[1])
root=Path(__file__).resolve().parents[1]
def read(data):return list(csv.reader(io.StringIO(data.decode('utf-8-sig'))))
def get(code,k):
    s=(src/(code+'.jlc')).read_text(encoding='utf8').replace(chr(92),'')
    if k=='mpn':return re.search('<title>([^|]+)',s)[1].strip()
    return re.search('"'+k+'":"?([^",}]+)',s)[1]
parts={}
for path in sorted((root/'packages').glob('*.zip')):
    with zipfile.ZipFile(path) as z:
        bom,cpl=[read(z.read(next(n for n in z.namelist() if n.endswith(k+'.csv')))) for k in ('BOM','CPL')]
        assert sorted(r[0] for r in cpl[1:])==sorted(ref for row in bom[1:] for ref in row[1].split(','))
        for mpn,refs,fp,code in bom[1:]:
            assert get(code,'mpn').lower()==mpn.lower(),(code,get(code,'mpn'),mpn)
            if 'shared-SMA-Standard' in path.name:parts[code]=('standard',refs)
            else:parts.setdefault(code,('option',refs))
for code,ref,mpn in [('C22807','R7','0603WAF1503T5E'),('C23214','R9','0603WAF680KT5E'),('C23247','R9','0603WAF820KT5E'),('C23235','R9','0603WAF750KT5E'),('C22936','L2','0603WAF100KT5E')]:
    assert get(code,'mpn')==mpn
    parts[code]=('fast',ref)
with (root/'assembly/availability.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('date use refs mpn code mode canPresaleNumber mounted_for_12 lossNumber url'.split())
    for code,(use,refs) in sorted(parts.items()):
        v=get(code,'canPresaleNumber')
        mode=get(code,'assemblyMode')
        demand=len(refs.split(','))*12
        w.writerow([datetime.date.today(),use,refs,get(code,'mpn'),code,mode,v,demand,get(code,'lossNumber'),'https://jlcpcb.com/partdetail/'+code])
        if int(v)<100 or mode!='smtWeld' or use=='fast':print(use,code,mode,v,demand)
