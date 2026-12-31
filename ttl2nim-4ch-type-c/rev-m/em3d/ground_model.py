"""Run in a separate prepared copy of em3d, with the same arguments as model.py."""
from pathlib import Path
script=Path(__file__).with_name('model.py').read_text(encoding='utf-8-sig')
anchor='  slab(cx-4,cx+4,yc-.6,yc+.6,0)'
assert script.count(anchor)==1
extra="""  slab(cx-4,cx+4,yc-2.8,yc+2.8,-1.6)
  for x in (cx-1.4,cx,cx+1.4):
   for yy in (yc-1.95,yc+1.95):
    box([x-.22,yy-.22,-1.6],[x+.22,yy+.22,0])
"""
exec(script.replace(anchor,extra+anchor))
