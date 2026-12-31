"""Confirm bottom copper, exposed mask and absence of stencil on all ten probes."""
from pathlib import Path
import csv,zipfile,re
root=Path(__file__).resolve().parents[1]
with (root/'docs/probes.csv').open() as f:rows=list(csv.reader(f))[1:]
assert [r[1] for r in rows]==['BAT_P','VEE','SHIELD','EN','TIME','CLK','DELAY','INV','DRV','SHIELD']
for k in ['shared-SMA','shared-LEMO','SMA-only']:
    d=root/'jlcpcba'/k
    with zipfile.ZipFile(d/(k+'-Gerber.zip')) as z:
        def layer(ext):return z.read(next(x for x in z.namelist() if x.endswith(ext))).decode()
        cu,mask,paste=map(layer,['.gbl','.gbs','.gbp'])
        for ref,net,x,y,dia in rows:
            pos=f'X{round((31.15-float(x))*1e6)}Y{round((25.5-float(y))*1e6)}D03*'
            for layerdata in (cu,mask):
                assert layerdata.count(pos)==1
                before=layerdata.split(pos)[0]
                tool=re.findall(r'^D(\d+)\*',before,re.M)[-1]
                assert f'%ADD{tool}C,{float(dia):.6f}*%' in layerdata
                if layerdata==cu:
                    assert re.findall(r'%TO.N,([^*]+)',before)[-1]==net
                    assert re.findall(r'%TO.P,([^,]+),',before)[-1]==ref
            assert pos not in paste and ',TP' not in paste
    for typ in ['BOM','CPL']:
        p=k+'-'+typ+'.csv'
        data=(d/p).read_text()
        assert not any(ref.startswith('TP') for row in csv.DictReader(data.splitlines()) for ref in row['Designator'].split(','))
        if typ=='BOM':
            assert 'TPS7A0225PDBVR,U4,SOT23_5,C1693617' in data
            codes={r:row['LCSC Part #'] for row in csv.DictReader(data.splitlines()) for r in row['Designator'].split(',')}
            assert dict(L2='C22859',R6='C23018',L1='C98085',C9='C1679',C10='C92670',R9='C23182',Q1='C193010',U3='C7832',R11='C23204',R12='C23018',C12='C37117',C13='C15850',C8='C15850').items() <= codes.items()
    print(k,'10 pads verified, LDO fitted')
