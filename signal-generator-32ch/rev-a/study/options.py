from pathlib import Path
import csv,os,sys,subprocess,zipfile,re
root=Path(__file__).resolve().parent
a=root.parent
def read(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(name,cols,rows):
    with (root/name).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(cols);w.writerows(rows)
z=zipfile.ZipFile(a.parent/'spartan7/work/s7all.zip')
def balls(model):
    data=z.read(f's7all/xc7s{model}ftgb196pkg.txt').decode()
    return {r.split()[0]:r.split()[1] for r in data.splitlines() if re.match(r'^\s*[A-HJ-NP]\d+\s',r)}
b=balls(6)
assert len(b)==196 and b==balls(15)=={x['pad']:x['function'] for x in read(a/'design/balls.csv')}
parts=read(a/'assembly/BOM-A-DRAFT.csv')
codes={'R19':'C1730253','R20':'C190610','R22':'C1704732','R23':'C190610','R25':'C4022530','R26':'C190610'}
for model in [15,6]:
    groups={}
    for item in parts:
        val,refs,fp,code=item.values()
        for r in refs.split(','):
            v,k=val,code
            if r in codes:assert v.endswith(' 0.1%') and k==codes[r]
            if r=='U1' and model==6:v='XC7S6-2FTGB196C';k='C5367455'
            groups.setdefault((v,fp,k),[]).append(r)
    refs=[x for rs in groups.values() for x in rs]
    assert len(refs)==len(set(refs))==126 and set(refs)=={r['Designator'] for r in read(a/'assembly/CPL-A-DRAFT.csv')}
    if model==15:continue
    save(f'S{model}-precision-DRAFT.csv',list(parts[0]),[(v,','.join(rs),fp,k) for (v,fp,k),rs in groups.items()])
dc=read(a/'pcb/dc-corners.csv')
m=[]
for extra in (0,2):
    if extra:
        subprocess.run([sys.executable,str(a/'si32/supply.py')],env=dict(os.environ,SG32_EXTRA=str(extra)),check=True)
    for rail,ma in [('1V0',43),('1V8',69),('2V5',460)]:
        vals=[r for r in read(root/'supply2.csv' if extra else a/'si32/supply.csv') if r['rail']==rail]
        drop=max(float(r['drop_mV']) for r in vals)
        rise=max(float(r['overshoot_mV']) for r in vals)
        for r in dc:
            if r['rail']==rail and float(r['load_mA'])==ma:
                m.append([rail,0 if rail=='2V5' else extra,r['tolerance_pct'],drop,rise,round(float(r['lower_margin_mV'])-drop,3),round(float(r['upper_margin_mV'])-rise,3)])
save('headroom.csv','rail extra_470n tol_pct droop_mV rise_mV remaining_low_mV remaining_high_mV'.split(),m)
