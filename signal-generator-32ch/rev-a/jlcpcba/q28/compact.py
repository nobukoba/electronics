import re,uuid,csv
from pathlib import Path
s=Path('../q27/sg32.kicad_pcb').read_text('utf8')
loc={'H2':(71.5,3.5),'H3':(71,56),'H4':(4,56),'J1':(37.5,53.5),
 'TP4':(73.3,12.4),'TP5':(73.3,16.3),'TP6':(69.35,7.6),'TP10':(72.65,23.35),'TP11':(73.2,26.4),
 'L3':(4.4,46.2),'C13':(5.7,50),'C62':(20.5,45.83)}
for i,k in enumerate(['C67','C69','C66','C64']):loc[k]=(24.8+3.25*i,45.95)
def fmt(x,y):return f'{100+x:.6f} {60+y:.6f}'
def move(m):
 a=m[0];r=re.search(r'\(property "Reference" "([^"]+)"',a)[1]
 if r not in loc:return a
 return re.sub(r'\(at ([\d.]+) ([\d.]+)',lambda g:'(at '+fmt(*loc[r]),a,count=1)
s=re.sub(r'(?ms)^\t\(footprint .*?^\t\)$',move,s)
pat=r'(?ms)^\t\((segment|via)\n.*?^\t\)$'
extras=[]
def wire(net,w,*pts):
 for u,v in zip(pts,pts[1:]):
  ident=uuid.uuid5(uuid.NAMESPACE_URL,str((net,u,v)))
  extras.append(f'\t(segment\n\t\t(start {fmt(*u)})\n\t\t(end {fmt(*v)})\n\t\t(width {w})\n\t\t(layer "F.Cu")\n\t\t(net "/{net}")\n\t\t(uuid "{ident}")\n\t)')
wire('SW3',.45,(9.86,45.95),(8.1,45.95),(7.65,45.5),(7.65,43.55),(3.05,43.55),(3.05,46.2))
wire('2V5',.8,(5.75,46.2),(7.25,47.7),(14.95,47.7),(35.95,47.7),(36.85,46.32))
wire('2V5',.6,(5.75,46.2),(5.75,48.6),(4.75,49.6),(4.75,50))
wire('2V5',.6,(14.89341,47.64343),(14.95,47.7))
for i in ['C62','C67','C69','C66','C64']:
 x,y=loc[i];dx=1.475 if i=='C62' else .775
 wire('2V5',.5,(x-dx,47.7),(x-dx,y))
wire('GND',.25,(6.65,50),(7.6,50))
wire('GND',.3,(21.975,45.83),(21,45.83))
wire('GND',.3,(25.575,45.95),(25.575,45.08),(28.825,45.08),(28.825,45.95))
wire('GND',.3,(32.075,45.95),(32.075,45.08))
wire('GND',.3,(35.325,45.95),(35.81538,45.24076))
gv={13.58:(7.6,50),38.46:(32.075,45.08),44.17:(21,45.83),41.19:(28.825,45.08)}
def tracks(m):
 a=m[0];n=re.search(r'\(net "([^"]*)"',a)[1];via=m[1]=='via'
 pts=[(round(float(x)-100,6),round(float(y)-60,6)) for x,y in re.findall(r'\((?:at|start|end) ([-\d.]+) ([-\d.]+)',a)]
 if n=='/SW3' or (not via and 'F.Cu' in a and n in ['/GND','/2V5'] and max(y for x,y in pts)>48):return ''
 if n=='/gap2' and pts[0][0]==76.684:return ''
 if n=='/TDO' and pts[0][0]==72:return ''
 def adjust(x,y):
  if n.startswith('/CH'):
   t=max(0,min(1,(y-41.5)/12.6));return x-2.5*t,y-5*t
  if via and n=='/GND' and y>48:return gv[round(x,2)]
  if n=='/2V5' and y>48:return (36.85,46.32) if x<39.7 else (37.38,46.35)
  if n=='/TDO' and x>70:return (69.35,7.6) if x>72 else (68.45,5.25)
  if n=='/TMS' and x>73:return (73.3,12.4) if x>75 else (72.2,12.4)
  if n=='/TDI' and x>72:return (73.3,16.3) if x>77.5 else (72.25,16.3) if x>75 else (71.5,15.55)
  if n=='/arm' and x>71:return (72.65,23.35) if x>74 else (71.45,23.35)
  if n=='/gap2' and x>74:return (73.2,26.4) if x>76 else (71.9,26.7)
  return x,y
 ps=iter(pts)
 return re.sub(r'\((at|start|end) ([-\d.]+) ([-\d.]+)\)',lambda g:'('+g[1]+' '+fmt(*adjust(*next(ps)))+')',a)
s=re.sub(pat,tracks,s)
k=s.index('\t(segment');s=s[:k]+'\n'.join(extras)+'\n'+s[k:]
for a,b in [('180 60)','175 60)'),('180 125)','175 120)'),('100 125)','100 120)'),('179.65 ','174.65 '),(' 124.65)',' 119.65)'),('158 112 0','163 107 0'),('161 111.5 0','163 105 0'),('171 90 0','165 97 0'),('173 77 0','169 77 0'),('REV A   Q27','REV A   Q28')]:s=s.replace(a,b)
Path('seed.kicad_pcb').write_text(s,'utf8')
with open('CPL-Q28.csv','w',newline='') as out:
 w=csv.writer(out)
 for row in csv.reader(open('../q27/CPL-Q27.csv')):
  r=row[0]
  if r in loc:row[1:3]=[f'{loc[r][0]:g}',f'{60-loc[r][1]:g}']
  elif r!='Designator':row[2]=f'{float(row[2])-5:g}'
  w.writerow(row)
