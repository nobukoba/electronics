import pcbnew as k,sys,re,uuid,json
from pathlib import Path
sys.path.insert(0,'../filter')
from reroute import pos
b=k.LoadBoard('../route8/sg32.kicad_pcb')
b.FindFootprintByReference('R36').SetValue('0R47')
net=k.NETINFO_ITEM(b,'/IN_DAMP');b.Add(net)
sch=Path('../route8/sg32.kicad_sch').read_text()
lines=sch.splitlines()
def clone(old,new,n1,n2,value,x,y):
 global sch
 i=next(i for i,l in enumerate(lines) if '(symbol(lib_id' in l and '"Reference" "'+old+'"' in l)
 a='\n'.join(lines[i-4:i+1])
 a=a.replace('"'+old+'"','"'+new+'"')
 ns=iter([n1,n2])
 a=re.sub(r'\(label "[^"]+"',lambda m:'(label "'+next(ns)+'"',a)
 a=re.sub(r'\(uuid ([^)]*)\)',lambda m:'(uuid '+str(uuid.uuid5(uuid.NAMESPACE_URL,new+m[1]))+')',a)
 uid=re.findall(r'\(uuid ([^)]*)\)',a)[4]
 a=re.sub(r'\(at (\d+\.\d+) (\d+\.\d+)',lambda m:'(at '+m[1]+' %.3f'%(float(m[2])+(101.6 if old=='R36' else 25.4)),a)
 a=re.sub(r'\(xy (\d+\.\d+) (\d+\.\d+)',lambda m:'(xy '+m[1]+' %.3f'%(float(m[2])+(101.6 if old=='R36' else 25.4)),a)
 if old=='R36':
  name='R_1206_3216Metric'
  src=Path('C:/Program Files/KiCad/10.0/share/kicad/footprints/Resistor_SMD.pretty',name+'.kicad_mod')
  a=a.replace('0R22',value).replace('Resistor_SMD:R_0603_1608Metric','SG32:'+name+'_plain')
 else:
  name='C0603_short'
  src=Path('SG32.pretty',name+'.kicad_mod')
  a=a.replace('SG32:'+name,'SG32:'+name+'_plain')
 text=src.read_text().replace('(footprint "'+name+'"','(footprint "'+name+'_plain"')
 text=re.sub(r'\(fp_line\b.*?\n\t\)',lambda m:m[0].replace('F.SilkS','Dwgs.User'),text,flags=re.S)
 name+='_plain'
 Path('SG32.pretty',name+'.kicad_mod').write_text(text)
 f=k.FootprintLoad(str(Path('SG32.pretty').resolve()),name)
 f.SetFPID(k.LIB_ID('SG32',name))
 b.Add(f);f.SetReference(new);f.SetValue(value);f.SetPosition(pos([x,y]));f.SetOrientationDegrees(90)
 for g in f.GraphicalItems():
  if isinstance(g,k.PCB_SHAPE) and g.GetLayer()==k.F_SilkS:g.SetLayer(k.Dwgs_User)
 f.Reference().SetVisible(False);f.Value().SetVisible(False)
 path=b.FindFootprintByReference(old).GetPath()
 path.pop_back();path.push_back(k.KIID(uid));f.SetPath(path)
 for p in f.Pads():
  p.SetNet(b.FindNet('/'+[n1,n2][int(p.GetNumber())-1]))
  print(new,p.GetNumber(),p.GetPosition(),p.GetNetname())
 sch=sch.replace('(sheet_instances',a+'\n(sheet_instances')
clone('R36','R38','RAW5','IN_DAMP','1R',7.545,6.7725)
clone('C77','C78','IN_DAMP','GND','10u',7.65,2.975)
Path('sg32.kicad_sch').write_text(sch.replace('0R22','0R47').replace('0R47','0R22',1))
for h in json.load(open('added.json'))+[[7.65,1.2]]:
 v=k.PCB_VIA(b);v.SetPosition(pos(h));v.SetWidth(510000);v.SetDrill(300000);v.SetNet(b.FindNet('/GND'));v.SetLayerPair(k.F_Cu,k.B_Cu);b.Add(v)
for net,pts in [('RAW5',[(5.725,7.45),(6.76,7.45),(7.545,8.235)]),('IN_DAMP',[(7.545,5.31),(7.545,3.855),(7.65,3.75)]),('GND',[(7.65,2.20),(7.65,1.2)])]:
 for a,c in zip(pts,pts[1:]):
  t=k.PCB_TRACK(b);t.SetLayer(k.F_Cu);t.SetWidth(400000);t.SetStart(pos(a));t.SetEnd(pos(c));t.SetNet(b.FindNet('/'+net));b.Add(t)
k.SaveBoard('sg32.kicad_pcb',b)
for name,extra in [('CPL-FIT50.csv','R38,7.545,43.2275,Top,90.0\nC78,7.65,47.025,Top,90.0'),('BOM-without-J1.csv','1R,R38,SG32:R_1206_3216Metric_plain,C17928')]:
 Path(name).write_text(Path('../route8',name).read_text().rstrip().replace('C36,C77','C36,C77,C78').replace('0R22','0R47').replace('C20686','C23411')+'\n'+extra+'\n')
import runpy; runpy.run_path('silk.py')
runpy.run_path('spacers.py')
