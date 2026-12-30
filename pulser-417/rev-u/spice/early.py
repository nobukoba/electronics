import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'rev-t/variants'))
from compare import *
here=Path(__file__).resolve().parent
sweep.__globals__['here']=here
def altered(v,*args,**kw):
    s=rcdeck(v,*args,**kw)
    return s.replace('LC12 mid','LC12 post')
run.deck=altered
if __name__=='__main__':
    opts=[(a,3900,c,27,r,j,e) for a,r,j in [(10,15,5.1),(10,10,5.1),(5.1,15,.03),(5.1,22,.03),(10,22,.03)] for c,e in itertools.product([1,3.9,10],[5.6,10,15,18])]
    sweep('early.csv',opts,10)
