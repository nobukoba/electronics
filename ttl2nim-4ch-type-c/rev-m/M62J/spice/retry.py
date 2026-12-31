import json,subprocess,csv,sys,concurrent.futures as cf
d=list(csv.reader(open('edges.csv')))
bad=[r for r in d[1:] if r[-1]!='ok']
def retry(step):
 x=[5,.2,0,.014,.0049,1,1,2,'stress',step,False,0,3.3,1.2]
 try:
  a=subprocess.run([sys.executable,'pulse.py',json.dumps(x)],timeout=26,capture_output=True,check=True)
  return x+json.loads(a.stdout.splitlines()[-1])+['ok']
 except Exception as e:return x+['']*12+[type(e).__name__]
with cf.ThreadPoolExecutor(4) as pool:
 with open('retry.csv','w',newline='') as h:
  w=csv.writer(h,lineterminator='\n');w.writerow(d[0])
  for row in pool.map(retry,[2.5,2,1.25,4]):w.writerow(row);h.flush()
