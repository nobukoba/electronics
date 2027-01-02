from pathlib import Path
import re
p=Path("sg32.kicad_pcb")
data=p.read_bytes()
for label,y in [('By NK & Codex',47.15),('Jan. 2, 2027',48.72)]:
 key=b'(gr_text "'+label.encode()+b'"'
 assert data.count(key)==1
 i=data.index(key)
 end=data.index(b'(justify mirror)',i)
 s=data[i:end]
 assert b'B.SilkS' in s
 for tag,val in [('at',f'137 {60+y:.2f} 0'),('size','1 1'),('thickness','0.17')]:
  s,c=re.subn(rb'\('+tag.encode()+rb' [^)]*\)',f'({tag} {val})'.encode(),s)
  assert c==1
 data=data[:i]+s.replace(b'Jan. 2, 2027',b'Jan. 3, 2027')+data[end:]
p.write_bytes(data)
