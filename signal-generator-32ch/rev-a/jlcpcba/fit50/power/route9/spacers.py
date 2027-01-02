from pathlib import Path
import math,json,uuid
def uid(name):
 return uuid.uuid5(uuid.NAMESPACE_URL,'sg32/route9/spacer/'+str(name))
p=Path('sg32.kicad_pcb')
s=p.read_bytes()
assert b'M2 spacer' not in s
parts=[]
for j,(face,x,y,a,b) in enumerate(json.load(open('hex.json'))):
 def xy(x,y):return f'{100+x:.6f} {60+y:.6f}'
 parts.append(f'(gr_line (start {xy(*a)}) (end {xy(*b)}) (stroke (width 0.16) (type default)) (layer "{face}.SilkS") (uuid "{uid(j)}"))')
for x in (4,71):
 for y in (4,46):
  radius=2.65/math.cos(math.pi/96)
  points=' '.join('(xy '+xy(x+radius*math.cos(i*math.pi/48),y+radius*math.sin(i*math.pi/48))+')' for i in range(96))
  parts.append(f'''(zone (net "") (layers "F&B.Cu") (uuid "{uid((x,y))}") (name "M2 spacer {x},{y}") (hatch edge 0.5)
  (connect_pads (clearance 0)) (min_thickness 0.1)
  (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))
  (fill (thermal_gap 0.3) (thermal_bridge_width 0.3)) (polygon (pts {points})))''')
i=s.rindex(b')')
p.write_bytes(s[:i]+('\n'.join(parts)+'\n').encode()+s[i:])
