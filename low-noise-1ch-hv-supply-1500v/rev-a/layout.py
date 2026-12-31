"""Fit study only. All panel holes provisional. mm, front y=0."""
from geometry import block,shaft,export
from pathlib import Path
from itertools import combinations
out=Path(__file__).parent
parts={}
def add(n,b,c): parts[n]=b
base=block(0,0,0,160,120,52).cut(block(3,3,3,154,114,51))
for name,x,r,depth,col in [('SET',24,5,30,'black'),('ARM',53,4,18,'orange'),('MON',82,6,22,'silver'),('HV',132,11,45,'gold')]:
    base=base.cut(shaft(x,-1,26,r+0.5,5))
    add(name,shaft(x,-5,26,r,depth+5),col)
add('dial',shaft(24,-21,26,16,16),'navy')
base=base.cut(block(17,116,10,12,5,7)).cut(shaft(65,116,26,3,6))
add('tray',base,'lightsteelblue')
add('lid',block(0,0,52,160,120,3),'slategray')
add('guard',block(100,3,3,3,48,48),'wheat')
add('board',block(9,53,9,142,63,1.6),'seagreen')
add('module-envelope',block(99,63,10.6,42,42,11),'silver')
add('USB',block(18,108,10.6,10,12,4),'gray')
for (m,u),(n,v) in combinations(parts.items(),2):
    assert not u.overlaps(v),(m,n)
export(parts,out)
print(len(parts),'solids, no nominal overlap')
