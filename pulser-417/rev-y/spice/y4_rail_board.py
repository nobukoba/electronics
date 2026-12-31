from y4_local import *
from itertools import product
def railcase(j):
    length,v,t=j
    src=with_local(length,-1,'nom',v,(dst/'0.2.inc').read_text())
    assert f'PULSE({v} ' in src
    tm,y,g,rail=probe((t,'nom',50,'trap'),10,src,False,'wave')
    return [*j,rail[0],*metrics(tm,y),sum(np.diff((g>rail/2).astype(int))==1)]
if __name__=='__main__':
    batch('../Y4/board/rail.csv',railcase,list(product([1,3],[2.456,2.4625,2.5,2.501,2.5375],[0,25,70])),'length rail temp initial_rail_mV '+fields+' v25 v100 tail absolute late drives')
