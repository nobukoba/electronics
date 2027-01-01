import json,sys,subprocess,csv
from pathlib import Path
exec(Path('circuit.py').read_text(encoding='utf-8-sig').split('if len(sys.argv)')[0])
with open('loading.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('probe_pF load_pF leading_ns trailing_ns n400'.split())
 for probe in [0,1,2,2.5,3,5]:
  for load in [2,5,8,9,10]:
   p=dict(params,probe=probe,load=load)
   out=subprocess.check_output([sys.executable,'-B','circuit.py',json.dumps(p),'2'],text=True,timeout=180)
   r=json.loads(out.splitlines()[-1]);w.writerow([probe,load,r[4],r[5],r[9]]);f.flush()
