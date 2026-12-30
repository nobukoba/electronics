from pathlib import Path
import csv,zipfile,shutil,tempfile,subprocess,sys,os
root=Path(__file__).resolve().parents[1]
j=root/'jlcpcba'
dest=j/'margin'
def read(p):
    with p.open(encoding='utf8') as f:return list(csv.reader(f))
with tempfile.TemporaryDirectory() as td:
    tmp=Path(td)
    for name in ('design','schematics','pcb'):
        shutil.copytree(root/name,tmp/name)
    for name in ('assembly','docs','gerber','jlcpcba'):
        (tmp/name).mkdir()
    f=tmp/'design/parts.py'
    s=f.read_text(encoding='utf8')
    for a,b in [("'150'","'180'"),("'2p'","'1p'"),("0603WAF1500T5E","0603WAF1800T5E"),("0603CG2R0C500NT","0603CG1R0C500NT"),("C22808","C22828"),("C1650","C37117")]:
        assert a in s
        s=s.replace(a,b)
    f.write_text(s,encoding='utf8')
    for name in ('schematic','board','orders'):
        if name=='orders':
            subprocess.run([os.environ['KICAD_CLI'],'pcb','drc','--refill-zones','--save-board','-o','drc.rpt','pcb/pulser-417.kicad_pcb'],cwd=tmp,check=True)
        subprocess.run([sys.executable,'design/'+name+'.py'],cwd=tmp,check=True)
    for name in ('SMA-only','shared-SMA','shared-LEMO'):
        for kind in ('CPL','BOM'):
            path=name+'-'+kind+'.csv'
            ref=j/name/path if kind=='CPL' else dest/(name+'-margin-BOM.csv')
            assert read(tmp/'jlcpcba'/name/path)==read(ref),path
        def canonical(lines):
            import re
            fixed=[]; shapes=[]; tools={}; tool=None; start=None; region=False; polarity=None
            for l in lines:
                if l.startswith(b'%ADD'):
                    idx,desc=re.match(rb'%ADD(\d+)(.*)',l).groups()
                    tools[b'D'+idx+b'*']=desc
                elif l in tools:tool=tools[l]
                elif l.startswith(b'%LP'):polarity=l;fixed.append(l)
                elif l==b'G36*':region=True;polygon=[]
                elif l==b'G37*':region=False;shapes.append((polarity,b"region",tuple(polygon)))
                elif region:polygon.append(l)
                elif not region and l.startswith(b'X') and l.endswith(b'D03*'):shapes.append((polarity,tool,l))
                elif not region and l.startswith(b'X') and l.endswith(b'D02*'):start=l[:-4]
                elif not region and l.startswith(b'X') and l.endswith(b'D01*'):
                    shapes.append((polarity,tool,start+b'>'+l));start=l[:-4]
                else:fixed.append(l)
            return fixed,sorted(shapes)
        def geometry(folder):
            with zipfile.ZipFile(folder/name/(name+'-Gerber.zip')) as z:
                assert not z.testzip()
                return {k:[l for l in z.read(k).splitlines() if not l.startswith((b'G04',b';',b'%TF',b'%TO',b'%TD',b'%TA'))] for k in z.namelist()}
        a,b=geometry(j),geometry(tmp/'jlcpcba')
        assert a.keys()==b.keys()
        for k in a:
            if a[k]!=b[k]:
                assert not k.endswith('.drl') and canonical(a[k])==canonical(b[k]),k
        print('Verified',name,len(a),'files')
    shutil.copy(tmp/'docs/circuit.pdf',dest/'shared-margin.pdf')
    shutil.copy(tmp/'jlcpcba/SMA-only-KiCad.zip',dest/'SMA-only-margin-KiCad.zip')
    shutil.copy(tmp/'docs/PP417-K-KiCad.zip',dest/'shared-margin-KiCad.zip')

