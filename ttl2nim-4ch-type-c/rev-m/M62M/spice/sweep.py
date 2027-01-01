import concurrent.futures as cf, itertools,subprocess,sys,csv,json
def test(x):
 try:
  r=subprocess.run([sys.executable,'-B','pulse.py',json.dumps(x)],capture_output=True,timeout=65,check=True)
  return [*x,*json.loads(r.stdout.splitlines()[-1]),'ok']
 except Exception as e:return [*x,*['']*12,type(e).__name__]
cases=[]
for vs,lc,width,probe,vin,corner in itertools.product([(4.75,.4,0,.0156,.007),(5,.2,0,.014,.0049),(5.25,.05,0,.014,.0049)],[(.25,2),(1,2),(2,5)],[1,2,20],[0,1],[2.4,3.3],[('MGR',1),('stress',1.2)]):
 cases.append([*vs,lc[0],width,lc[1],corner[0],5,False,probe,vin,corner[1]])
cases+=[a[:9]+[2.5]+a[10:] for a in cases if a[5]==2 and a[6]==20 and a[12]==3.3]
with open('edges.csv','w',newline='') as f,cf.ThreadPoolExecutor(4) as pool:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('V R Vf IQ ICC length_m width_ns pF case step_ps wave probe_pF vin_V scale nimDC rxMin diffMax lpMin lpMax hits200 hits400 hits600 leading_ns trailing_ns arrival_ns width400_ns status'.split())
 for row in pool.map(test,cases):w.writerow(row);f.flush()


