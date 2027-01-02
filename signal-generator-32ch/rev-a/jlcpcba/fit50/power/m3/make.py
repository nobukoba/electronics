from pathlib import Path
import json,math,re,shutil,uuid
src=Path('../route9')
def adapt(s):
 return s.replace('MountingHole:MountingHole_2.2mm_M2','SG32:MountingHole_3.3mm_M3').replace('"Value" "M2"','"Value" "M3"')
for n in ['sg32.kicad_sch','SG32.kicad_sym']:
 Path(n).write_text(adapt((src/n).read_text()))
for n in ['fp-lib-table','sym-lib-table','sg32.kicad_pro','sg32.kicad_dru']:shutil.copyfile(src/n,n)
shutil.copytree(src/'SG32.pretty','SG32.pretty',dirs_exist_ok=True)
s=adapt((src/'sg32.kicad_pcb').read_text())
s=s[:s.index('(gr_line (start ')]
def change(m):
 f=m[0]
 for x,u in [(104,103.47),(171,171.53)]:
  for y,v in [(64,63.29),(106,106.71)]:f=f.replace(f'(at {x} {y})',f'(at {u} {v})')
 return f.replace('2.2mm, M2','3.3mm, M3').replace('mountinghole M2','mountinghole M3').replace('(end 2.2 0)','(end 3.0 0)').replace('(end 2.45 0)','(end 3.16 0)').replace('(size 2.2 2.2)','(size 3.3 3.3)').replace('(drill 2.2)','(drill 3.3)')
s,n=re.subn(r'\(footprint "SG32:MountingHole_3.3mm_M3".*?\n\t\)',change,s,flags=re.S)
assert n==4
f=re.search(r'\(footprint "SG32:MountingHole_3.3mm_M3".*?\n\t\)',s,re.S)[0]
f=re.sub(r'\n\t\t\((uuid|at|path|sheetname|sheetfile) .*?\n','\n',f)
f=re.sub(r'\n\t\t\((uuid|at|path|sheetname|sheetfile) [^\n]*','',f)
f=re.sub(r'"Reference" "H."','"Reference" "REF**"',f.replace('SG32:MountingHole','MountingHole'))
Path('SG32.pretty/MountingHole_3.3mm_M3.kicad_mod').write_text(f.replace('(footprint "MountingHole_3.3mm_M3"','(footprint "MountingHole_3.3mm_M3" (version 20241229) (generator "pcbnew")'))
hexes=[]
for x in (3.47,71.53):
 for y in (3.29,46.71):
  pts=[(x+2.5/math.cos(math.pi/6)*math.cos(i*math.pi/3),y+2.5/math.cos(math.pi/6)*math.sin(i*math.pi/3)) for i in range(6)]
  for face in ['F','B']:
   for a,b in zip(pts,pts[1:]+pts[:1]):hexes.append([face,x,y,a,b])
Path('hex.json').write_text(json.dumps(hexes))
Path('sg32.kicad_pcb').write_text(s+')\n')
exec((src/'spacers.py').read_text().replace('M2 spacer','M3 spacer').replace('(4,71)','(3.47,71.53)').replace('(4,46)','(3.29,46.71)').replace('2.65/','3.16/'))
