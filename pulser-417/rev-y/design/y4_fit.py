# Execute in isolated export only
import os,subprocess,sys,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
work=Path(os.environ['Y3_WORK'])
assert work.resolve()!=root and (work/'design/parts.py').exists()
dst=work/'compact'
dst.mkdir(exist_ok=True)
s=(root/'compact/build.py').read_text().replace("'R10','C14'","'C14','C9'").replace("w,d,h={'27nH'", "w,d,h={'TLV803S':(2.6,3.05,1.25),'15R':(1.10,.60,.55),'47R':(1.10,.60,.55),'18nH':(1.75,1.09,1.10),'27nH'")
s=s.replace('H=10.1 if mode=="sma" else 12.6','H=10.55 if mode=="sma" else 13.05')
# Open relief around the battery-facing side of the two right screw posts.
if not os.getenv('Y3_EM_CASE'):
    s=s.replace('foot=box(x-1.6,y-2.55,zt,4.2,5.1,H-zt)', 'foot=cut(box(x-1.20,y-2.55,zt,3.80,5.1,H-zt),box(x-1.35,y-1.2,zt-.1,1.4,2.4,H-zt+.1))')
    s=s.replace('9.95,3,5.1,H-9.95','10.30,3,5.1,H-10.30')
assert "'47R'" in s
(dst/'build.py').write_text(s)
subprocess.run([sys.executable,'compact/build.py'],cwd=work,check=True)
for f in ('nut-check.csv','sma-gaps.csv','lemo-gaps.csv'):
    shutil.copy(dst/f,root/'timing/Y4/board'/f)

if not os.getenv('Y3_EM_CASE'):
    for f in ('sma-case.zip','lemo-case.zip'):
        shutil.copy(dst/f,root/'timing/Y4/board'/f)
