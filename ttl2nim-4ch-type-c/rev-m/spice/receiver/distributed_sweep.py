"""Compare the initially quiet path with 64/128 sections per cable."""
import subprocess,sys,concurrent.futures,csv,itertools
def evaluate(args):
 size,*x=args
 try:
  p=subprocess.run([sys.executable,'-c',f'import distributed as c;print(",".join(map(str,c.test{tuple(args)})))'],capture_output=True,text=True,timeout=160,check=True)
  row=p.stdout.strip().splitlines()[-1].split(',')
  assert len(row)==16
  return [size]+row+['ok']
 except (subprocess.TimeoutExpired,subprocess.CalledProcessError,AssertionError) as e:return list(args)+['']*11+[type(e).__name__]
with open('distributed.csv','w',newline='') as f,concurrent.futures.ThreadPoolExecutor(1) as ex:
 w=csv.writer(f)
 w.writerow('sections Rs first nH ripple_V step_ps n1 n2 n3 n4 rx1_pp_mV ref1_pp_mV vc1_pp_mV vp1_pp_mV vm1_pp_mV on2_V ref0_V status'.split())
 for r in ex.map(evaluate,itertools.product((64,128),(50,40),(1.8,1.5,3.3,0),(1,3),(.05,),(6,4))):w.writerow(r);f.flush()
