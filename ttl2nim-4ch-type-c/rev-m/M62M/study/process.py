import csv,zipfile,math,re,os
from pathlib import Path
import shapely as sh
from shapely.affinity import translate
root=Path(__file__).resolve().parent
os.chdir(root.parent)
def read(file):
 return list(csv.DictReader(open('dfm/'+file+'.csv')))
def save(file,head,rows):
 with open(root/(file+'.csv'),'w',newline='') as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
tht=read('tht')
assert len(tht)==45
def gaps():
 for group in ['all','TP','parts']:
  g=[float(r['gap_mm']) for r in tht if group=='all' or r['smd'].startswith('TP')==(group=='TP')]
  for delta in [-100,-50,-25,-10,-5,0,50,100,200,300,500,750,1000,1050]:
   vals=[round(x+delta/1000,5) for x in g]
   yield group,delta,min(vals),sum(x<2.03 for x in vals),sum(2.03<=x<3.05 for x in vals),sum(x>=3.05 for x in vals)
save('spacing','group delta_um min_mm below2030 middle above_or_at3050',gaps())
def paste():
 for r in read('stencil'):
  for t in [75,80,85,90,100,110,120]:
   u=float(r['M62M_mm2'])*t
   yield r['pads'],t,round(u,4),round(u/float(r['TI_example_mm2'])-100,3)
save('thickness','pads thickness_um volume_nL delta_pct_TI100',paste())
exec(Path('dfm/steps.py').read_text(encoding='utf-8-sig').split('out=[]')[0])
def grouping():
 local=set(k for k,t,a in shapes if t==80)
 for seed in sorted(local):
  for margin in [.15,.18,.2,.25,.3,.4,.5]:
   refs={seed}
   while True:
    env=sh.union_all([a for k,t,a in shapes if k in refs]).envelope
    add={k for k,t,a in shapes if k not in refs and env.distance(a)<2*margin-1e-8}
    if not add:break
    refs.update(add)
   gap,k=min(((env.distance(a),k) for k,t,a in shapes if k not in refs),default=(999,'none'))
   yield seed,margin,' '.join(sorted(refs)),' '.join(sorted(refs-local)),k,round(gap/2,5),round(sum(a.area*20 for k,t,a in shapes if k in refs-local),3)
save('groups','seed margin_mm group newly_thinned nearest room_mm paste_loss_nL',grouping())
