"""Offline regression summary. Run inside rev-y after the fabrication sweeps."""
import csv, hashlib, math, sys, zipfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
here=root/'timing/short5/stability/fab'


def require(condition, label):
    if not condition:
        raise ValueError(label)


def read(path, n):
    with path.open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    require(len(rows)==n,(path,len(rows),n))
    return rows


def check_cad():
    release=here/'Y1F'
    old=here.parent/'Y1G'
    require((release/'Y1F.cir').read_text()==(old/'Y1G.cir').read_text().replace(
        'Rev Y1G','Rev Y1F').replace('R7 pin vp 10000','R7 pin vp 5600'),'netlist')
    def unpack(folder,version):
        lines=(folder/'SHA256SUMS.txt').read_text().splitlines()
        require(len(lines)==2,'ZIP manifest')
        for line in lines:
            digest,filename=line.split()
            require(hashlib.sha256((folder/filename).read_bytes()).hexdigest()==digest,filename)
        with zipfile.ZipFile(folder/f'PP417-{version}-shared-SMA-Standard-DRAFT.zip') as z:
            require(z.testzip() is None,version)
            bom=z.read(version+'-BOM.csv').decode().splitlines()
            require(bom==(folder/(version+'-BOM.csv')).read_text().splitlines(),'BOM')
            refs={r:(part,package,code) for part,names,package,code in list(csv.reader(bom))[1:]
                  for r in names.split(',')}
            require(len(refs)==32,'placement count')
            return refs,z.read(version+'-CPL.csv'),z.read(version+'-Gerber.zip')
    a,c,g=unpack(old,'Y1G')
    b,d,h=unpack(release,'Y1F')
    require(c==d and g==h,'CPL/Gerber delta')
    require(b==dict(a,R7=('0603WAF5601T5E','R0603','C23189')),'R7 delta')


def key(r):
    return tuple(r[k] for k in ('local','mc','temp_C','Q1','Z0','method'))


def main():
    check_cad()
    read(root/'em/fab-local.csv',26)
    read(root/'em/fab-section.csv',15)
    read(here/'tune.csv',40)
    read(here/'second.csv',56)
    read(here/'r7.csv',40)
    internal=read(here/'internal.csv',24)
    for row in internal:
        require(all(row[k]=='1' for k in ('rb_half','Vbe500mV','Ic5mA','hits')),row)
    mesh=read(here/'mesh-noise.csv',180)
    print('Mesh runs with extra crossings (no noise):',
          sum(r['raw_hits10']!='1' for r in mesh if r['rms_mV']=='0' and r['threshold_abs_mV']=='10'))
    totals=[]
    for label,local in [('seven0.2','none'),('fabHighZ','local0'),('fabLowZ','local1')]:
        fit=read(here/(label+'-fit.csv'),301)
        require(max(float(r['sigma_fit']) for r in fit)<=1.000001,label)
        for variant in ('Y1G','Y1F'):
            new=variant=='Y1F'
            name=('Y1F-' if new else '')+label
            rows=read(here/(name+'.csv'),67+4*(local!='none')+36*new)
            keys=set(map(key,rows))
            require(len(keys)==len(rows),name)
            if not new:
                controls=keys
            require(controls<=keys,'unpaired controls')
            for r in rows:
                require(all(math.isfinite(float(v)) for k,v in r.items()
                            if k not in ('EM','local','Q1','method')),r)
            nominal,=[r for r in rows if key(r)==(local,'-1','25','nom','50','gear')]
            low=min(rows,key=lambda r:float(r['low_after_reset_mV']))
            bad=[r for r in rows if r['hits']!='1']
            pp=lambda k:max(float(r[k+'_pp_110_160ns']) for r in rows)
            nondecay=sum(any(float(r[k+'_pp_110_160ns'])>=float(r[k+'_pp_60_110ns'])
                             for k in ['out_mV','vbe_mV','pin_mV','ic_mA']) for r in rows)
            totals.append([variant,label,len(rows),len(controls),sum(key(r) in controls for r in bad),
                           len(bad),*(nominal[k] for k in ('amplitude_mV','FWHM_ns','positive_mV')),
                           low['low_after_reset_mV'],low['mc'],low['temp_C'],low['Q1'],low['Z0'],
                           sum(r['drives']!='1' for r in rows),nondecay,
                           *map(pp,['out_mV','vbe_mV','pin_mV','ic_mA'])])
            print(*totals[-1])
    if '--check' in sys.argv:
        saved=read(here/'summary.csv',6)
        for r,row in zip(saved,totals):
            require(list(r.values())==list(map(str,row)),'stale summary')
        print('PASS fabrication archive, raw counts and summary')
        return
    with (here/'summary.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('variant board n paired_n paired_extra extra amplitude_mV FWHM_ns positive_mV worst_mV mc temp_C Q1 Z0 logic_recross nondecay max_out_pp_mV max_vbe_pp_mV max_pin_pp_mV max_ic_pp_mA'.split())
        w.writerows(totals)


if __name__=='__main__':
    main()
