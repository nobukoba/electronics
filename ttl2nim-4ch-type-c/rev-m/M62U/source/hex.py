from pathlib import Path
import uuid,re
p=Path('KiCad/M62U.kicad_pcb')
a=p.read_bytes().decode()
assert 'M62U-hex' not in a
lines=[]
for x,y,s in [(3.45,3.7,'H1'),(3.45,56.6,'H2'),(50.05,3.7,'H3'),(50.05,56.6,'H4')]:
 x+=85.125;y+=44.05
 v=[(0,-3.36),(3.1,-2.05),(3.1,2.05),(0,3.36),(-3.1,2.05),(-3.1,-2.05)]
 for layer in ['F.SilkS','B.SilkS']:
  seg=list(zip(v,v[1:]+v[:1]))
  if s=='H1':seg[1:2]=[(v[1],(3.1,-.24)),((3.1,.64),v[2])]
  for j,((u,w),(q,b)) in enumerate(seg):
   id=uuid.uuid5(uuid.NAMESPACE_URL,f'M62U-hex-{s}-{layer}-{j}')
   assert str(id) not in a
   lines.append(f'\t(gr_line (start {x+u:.4f} {y+w:.4f}) (end {x+q:.4f} {y+b:.4f}) (stroke (width 0.15) (type solid)) (layer "{layer}") (uuid "{id}"))\n')
idx=a.rindex('\n)')+1
p.write_bytes((a[:idx]+''.join(lines)+a[idx:]).encode())
