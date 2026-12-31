# Execute in isolated export only
import os,subprocess,sys,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
work=Path(os.environ['Y2_WORK'])
assert work.resolve()!=root and (work/'design/parts.py').exists()
dst=work/'compact'
dst.mkdir(exist_ok=True)
s=(root/'compact/build.py').read_text().replace("'R10','C14'","'R10','C14','C9','C12'").replace("w,d,h={'27nH'", "w,d,h={'8R2':(1.10,.60,.55),'56nH':(1.75,1.09,1.10),'27nH'")
assert "'8R2'" in s
(dst/'build.py').write_text(s)
subprocess.run([sys.executable,'compact/build.py'],cwd=work,check=True)
for f in ('nut-check.csv','sma-gaps.csv','lemo-gaps.csv'):
    shutil.copy(dst/f,root/'timing/Y2/audit'/f)
