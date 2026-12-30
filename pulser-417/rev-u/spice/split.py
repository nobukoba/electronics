import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'rev-t/variants'))
from compare import *
here=Path(__file__).resolve().parent
sweep.__globals__['here']=here
def altered(v,*args,**kw):
    s=rcdeck(v[:7],*args,**kw)
    return s.replace('LC12 mid',f'L14 post la .6n\nR14 la lb .1\nC14 lb vp {v[7]}p\nLC12 mid')
run.deck=altered
if __name__=='__main__':
    opts=[(a,3900,1,27,r,j,e,c) for a,r,j in [(5.1,15,5.1),(10,15,.03),(10,10,5.1),(5.1,15,.03),(5.1,22,.03)] for c,e in itertools.product([3.9,6.8,10,12,15],[1,3.9,6.8])]
    sweep('split.csv',opts,10)
    p=here/'split.csv'
    p.write_text(p.read_text().replace('C12,peak','C12,C14,peak'))
