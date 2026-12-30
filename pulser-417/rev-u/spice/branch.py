import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'rev-t/variants'))
from compare import *
here=Path(__file__).resolve().parent
sweep.__globals__['here']=here
def altered(v,*args,**kw):
    s=rcdeck(v,*args,**kw)
    return s.replace('R5 pad5 match','R5 pad5 damp').replace('LC12 mid','LC12 damp').replace(' mid ',' match ')
run.deck=altered
if __name__=='__main__':
    opts=[(a,3900,c,27,r,j,e) for r,j in [(22,.03),(22,5.1),(15,5.1),(15,10),(10,10)] for a,c,e in itertools.product([5.1,10,22,33],[1,3.9],[10,15,22])]
    sweep('branch.csv',opts,10)
