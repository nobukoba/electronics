import csv,sys,subprocess,json
d=list(csv.reader(open('edges.csv')))
with open('retry.csv','w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(d[0])
 for row in d[1:]:
  if row[-1]=='ok':continue
  a=[v if k==8 else False if k==10 else float(v) for k,v in enumerate(row[:14])]
  for step in [2.5,2,1.25]:
   a[9]=step
   try:
    p=subprocess.run([sys.executable,'pulse.py',json.dumps(a)],timeout=65,check=True,capture_output=True)
    w.writerow(a+json.loads(p.stdout.splitlines()[-1])+['ok']);f.flush()
   except Exception as e:print(type(e).__name__)

