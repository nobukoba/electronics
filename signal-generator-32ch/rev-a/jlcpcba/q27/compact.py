import re,csv,json
from pathlib import Path
s=Path('../q25/sg32.kicad_pcb').read_text('utf8')
def trans(x,y):
 if y>=120:return x-5,y-7
 if y>=100:
  t=min(1,(y-100)/20)
  return x-5*t,y-7*t
 if x>=169 and y<87:
  if y==74:return x,y
  if y<71 and x>180.5:return x-10,y-3
  if y<68:return min(x,172),y
  if y<76:return 168.5+(x-170)*.92,y
  return x-4.4-(x-173)*.06,y
 return x,y
def shift(r):
 if r=='C62':return 0,-.32
 if r=='J1':return -5,-7
 if r.startswith('H'):return (-10 if r in ['H2','H3'] else 0,-7 if r in ['H3','H4'] else 0)
 if r.startswith('TP'):
  i=int(r[2:])
  if i==6:return -10,-3
  if i<=5:return -1.5-.2032*(i-1),0
  if i<=11:return -4.4-.1524*(i-7),0
 return 0,0
def move(m):
 a=m[0];r=re.search(r'\(property "Reference" "([^"]+)"',a)[1]
 dx,dy=shift(r)
 return re.sub(r'\(at ([\d.]+) ([\d.]+)',lambda g:f'(at {float(g[1])+dx:.6f} {float(g[2])+dy:.6f}',a,count=1)
s=re.sub(r'(?ms)^\t\(footprint .*?^\t\)$',move,s)
pat=r'(?ms)^\t\((segment|via)\n.*?^\t\)$'
def tracks(m):
 a=m[0];n=re.search(r'\(net "([^"]*)"',a)[1]
 if n.startswith('/CH') and m[1]=='segment':
  import uuid
  (x,y),(X,Y)=[tuple(map(float,v)) for v in re.findall(r'\((?:start|end) ([\d.]+) ([\d.]+)',a)]
  for cut in (100,106,112,120):
   if min(y,Y)+.05<cut<max(y,Y)-.05:
    mid=f"{x+(X-x)*(cut-y)/(Y-y):.6f} {cut}"
    one=re.sub(r'\(end .*?\)',f'(end {mid})',a)
    two=re.sub(r'\(start .*?\)',f'(start {mid})',a)
    two=re.sub(r'\(uuid .*?\)',f'(uuid "{uuid.uuid5(uuid.NAMESPACE_URL,a+mid)}")',two)
    return re.sub(pat,tracks,one+chr(10)+two)
 def f(g):
  x,y=map(float,g.groups()[1:])
  if n=='/1V8' and 118<x<119 and y>103:x-=1.2
  if n=='/2V5' and x==141.01003 and ('B.Cu' in a or m[1]=='via'):x,y=139.45,108.55
  elif n=='/2V5' and y>111 and x>140 and x<144 and ('B.Cu' in a or m[1]=='via'):x,y=trans(x,y)
  elif n.startswith('/CH') and y<100:pass
  elif n.startswith('/CH') or y>117 or y<85:x,y=trans(x,y)
  if 141.3<x<145.4 and y==110.8:y-=.32
  if 116.3<x<116.75 and 105.7<y<106.9 and n=='/GND':x+=.18
  if x==105.7 and y==91:x+=.08
  if x==152 and y==71.7:y+=.08
  if x==157.2 and y==69.95:y+=.1
  return f'({g[1]} {x:.6f} {y:.6f})'
 return re.sub(r'\((at|start|end) ([-\d.]+) ([-\d.]+)\)',f,a)
s=re.sub(r'(?ms)^\t\((segment|via)\n.*?^\t\)$',tracks,s)
import uuid
extra=next(m[0] for m in re.finditer(pat,s) if "2V5" in m[0] and "141.010030 111.189980" in m[0] and "F.Cu" in m[0])
extra=re.sub(r'\(start .*?\)', '(start 138.8 110.1)',extra)
extra=re.sub(r'\(end .*?\)', '(end 139.450000 108.550000)',extra)
extra=re.sub(r'\(uuid .*?\)',f'(uuid "{uuid.uuid5(uuid.NAMESPACE_URL,extra)}")',extra)
s=s[:s.index(chr(9)+'(segment')]+extra+chr(10)+s[s.index(chr(9)+'(segment'):]
for a,b in [('190 60)','180 60)'),('190 132)','180 125)'),('100 132)','100 125)'),('189.65 ','179.65 '),(' 131.65)',' 124.65)'),('145 118 0','158 112 0'),('166 118.5 0','161 111.5 0'),('176 66.5 0','171 90 0'),('178 77 0','173 77 0'),('REV A   Q25','REV A   Q27')]:s=s.replace(a,b)
Path('seed.kicad_pcb').write_text(s,'utf8')
with open('CPL-Q27.csv','w',newline='') as out:
 w=csv.writer(out)
 for row in csv.reader(open('../q25/CPL-Q25.csv')):
  if row[0]!='Designator':row[2]=f"{float(row[2])-7+(.32 if row[0]=='C62' else 0):g}"
  w.writerow(row)
