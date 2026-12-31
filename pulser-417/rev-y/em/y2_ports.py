# Run only on the isolated Y2 board export. Drive OUT toward the opposite shield pad.
from pathlib import Path
import sys
p=Path(__file__).with_name('seven.py')
s=p.read_text().replace('axis,bot,1,1,1.4','axis,bot,1,-1,2.4')
assert 'axis,bot,1,-1,2.4' in s
s=s.replace('while metal[i+dx*r,j+dy*r,bot]==0:', 'while 0<=i+dx*r<m[0] and 0<=j+dy*r<m[1] and metal[i+dx*r,j+dy*r,bot]==0:')
exec(compile(s,str(p),'exec'))
