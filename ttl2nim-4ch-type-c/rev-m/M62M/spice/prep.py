from pathlib import Path
import csv,os,json,re
rev=Path(os.environ['REV']);d=rev/'MGR/spice'
a=json.load(open('../pcb/layout.json'))
def sig(n):return re.fullmatch('(IN|LP|Q|NIM|SUM|DRV)[1-4]',n)
with open('geometry.csv','w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('net kind x y w h endX_or_drill endY'.split())
 for n,x,y,X,Y,W,L in a['lines']:
  if sig(n):w.writerow([n,'line',x,y,W,0,X,Y])
 for r,u in a['parts'].items():
  if r.startswith('TP'):continue
  for x,y,W,H,z,h,n in u[-1]:
   if sig(n):
    if z%180:W,H=H,W
    w.writerow([n,'pth' if h else 'pad',x,y,W,H,h,0])
Path('board_values.py').write_text((d/'board_values.py').read_text().replace("'../../spice/receiver/field.csv'","str(Path(os.environ['REV'])/'spice/receiver/field.csv')").replace('import csv','import os\nfrom pathlib import Path\nimport csv'))
s=(d/'edges.py').read_text().split('def sweep():')[0].replace('d.parents[1]',"Path(os.environ['REV'])").replace('rs+.052','rs+.0283').replace('sw-5*','sw-4.8*').replace('sw-8.5*','sw-8.3*').replace('step=5,wave=False','step=5,wave=False,probe=0,vin=3.3,k=1').replace('a.net(rf=560','a.net(k=k,rf=560').replace("    t,x,y,z=a.run",'''    net=net.replace('pulse(0 3.3',f'pulse(0 {vin}')
    if probe:net+=f'\\nCprobe q 0 {probe}p\\n'
    t,x,y,z=a.run''')
s+="""
if __name__=='__main__':
 import json
 print(json.dumps(signal(*json.loads(sys.argv[-1]))))
"""
Path('pulse.py').write_text(s)


