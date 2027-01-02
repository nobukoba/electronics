"""KiCad 10. Build a separate input-filter study from the power routing checkpoint."""
from pathlib import Path
import re,uuid,shutil
import pcbnew as k
from markings import markings
base=Path('../../../q30')
def new(m):return m[1]+str(uuid.uuid5(uuid.NAMESPACE_URL,'SG32:pi:'+m[2]))
def ids(s):return re.sub(r'(\(uuid "?)([0-9a-f-]{36})',new,s)
sch=(base/'sg32.kicad_sch').read_text('utf8').splitlines()
i=next(i for i,a in enumerate(sch) if a.startswith('(symbol(lib_id "SG32:C8")') and '"Reference" "C8"' in a)
frag=ids('\n'.join(sch[i-4:i+1])).replace('"C8"','"C77"').replace('"EXT5"','"SOFT5"')
for y in ['251.460','245.110','247.650']:frag=frag.replace(y,f'{float(y)+228.6:.3f}')
sid=re.search(r'\(symbol\(lib_id .*?\(uuid ([0-9a-f-]+)',frag)[1]
sch.insert(-1,frag)
Path('sg32.kicad_sch').write_text('\n'.join(sch)+'\n','utf8')
for name in ['sg32.kicad_pro','sg32.kicad_dru','sym-lib-table']:shutil.copyfile('../'+name,name)
Path('fp-lib-table').write_text(Path('../fp-lib-table').read_text().replace('../../../pcb','../../../../pcb'))
shutil.copyfile(base/'SG32.kicad_sym','SG32.kicad_sym')
bom=(base/'BOM-without-J1.csv').read_text('utf8').replace('C8,C10,C12,C34,C36','C8,C10,C12,C34,C36,C77')
assert bom.count('C77')==1
Path('BOM-without-J1.csv').write_text(bom,'utf8')
s=Path('../sg32.kicad_pcb').read_text('utf8')
fp=next(a for a in re.findall(r'(?ms)^\t\(footprint .*?^\t\)$',s) if '"Reference" "C8"' in a)
newfp=ids(fp).replace('b4d8b177-70a1-5bf4-a726-4dc1bd947698',sid).replace('"C8"','"C77"').replace('114.72 76.96','109.35 73.45').replace('"/EXT5"','"/SOFT5"')
s=s.replace(fp,fp+'\n'+newfp).replace('115.825 74)','116.575 73.45)').replace('116.725 74)','117.575 73.45)')
def drop(m):
 a=m[0]
 x,y=map(float,re.search(r'\((?:at|start) ([\d.]+) ([\d.]+)',a).groups())
 if '(net "/FB1")' in a or '(net "/GND")' in a and 109<x<111.7 and 72<y<74.5:return ''
 return a
s=re.sub(r'(?ms)^\t\((?:via|segment)\n.*?^\t\)$',drop,s)
# Keep the revision date readable from the back of the board.
date_mark = """	(gr_text "Jan. 2, 2027"
		(at 137.5 90 0)
		(layer "B.SilkS")
		(uuid "60407ae8-097f-47d6-9684-68103b7427ec")
		(effects
			(font
				(size 1.25 1.25)
				(thickness 0.2)
			)
			(justify mirror)
		)
	)
"""
assert "\t(gr_line" in s and "Jan. 2, 2027" not in s
s = s.replace("\t(gr_line",markings()+date_mark+"\t(gr_line",1)
Path('sg32.kicad_pcb').write_text(s,'utf8')
b=k.LoadBoard('sg32.kicad_pcb')
def v(x,y):return k.VECTOR2I(round((x+100)*1e6),round((y+60)*1e6))
F=b.FindFootprintByReference
F('R20').SetPosition(v(12.55,13.45))
F('R19').SetPosition(v(15.75,13.45))
def wire(net,w,*pts):
 for a,c in zip(pts,pts[1:]):
  t=k.PCB_TRACK(b);t.SetNet(b.FindNet('/'+net));t.SetLayer(k.F_Cu);t.SetWidth(round(w*1e6));t.SetStart(v(*a));t.SetEnd(v(*c));b.Add(t)
def via(x,y):
 t=k.PCB_VIA(b);t.SetNet(b.FindNet('/GND'));t.SetPosition(v(x,y));t.SetWidth(510000);t.SetDrill(300000);t.SetLayerPair(k.F_Cu,k.B_Cu);b.Add(t)
wire('SOFT5',.6,(6.5,13.15),(6.8,13.45),(8.575,13.45))
wire('GND',.35,(10.125,13.45),(10.125,12.48))
via(10.125,12.48)
wire('GND',.35,(11.725,13.45),(11.725,12.48))
via(11.725,12.48)
wire('FB1',.18,(12.1375,15.0551),(13.375,13.45),(14.925,13.45))

g={f.GetReference():k.SHAPE_POLY_SET(f.GetCourtyard(k.F_CrtYd)) for f in b.GetFootprints()}
print(len(g),[(n,m) for n in g for m in g if n<m and g[n].Collide(g[m],0)])
assert len(g)==155
from reroute import route
route(b)
k.SaveBoard('sg32.kicad_pcb',b)
