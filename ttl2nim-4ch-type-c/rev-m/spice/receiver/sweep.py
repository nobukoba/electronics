"""One ngspice instance per condition. Retain timeouts explicitly."""
import os, sys, csv, subprocess, itertools, concurrent.futures
def trial(row):
 try:
  p=subprocess.run([sys.executable,'-c',f'import coupled as c;print(",".join(map(str,c.test{row})))'],timeout=100,capture_output=True,text=True)
  if p.returncode:return [*row,*['']*11,'failed']
  r=p.stdout.strip().splitlines()[-1].split(',')
  assert len(r)==16
  return r+['ok']
 except subprocess.TimeoutExpired:return [*row,*['']*11,'timeout']
if __name__=='__main__':
 cases=list(itertools.product((50,40),('pulse',0,1.5,1.8,3.3),(1,3),(.05,),(6,4)))
 with open('linked.csv','w',newline='') as f,concurrent.futures.ThreadPoolExecutor(2) as ex:
  w=csv.writer(f)
  w.writerow('Rs first nH ripple_V step_ps n1 n2 n3 n4 rx1_pp_mV ref1_pp_mV vc1_pp_mV vp1_pp_mV vm1_pp_mV on2_V ref0_V status'.split())
  for row in ex.map(trial,cases):w.writerow(row);f.flush()
