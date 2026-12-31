"""Screen the cold 48/52 ohm return and its opposite before full replays."""
from fab import out, probe, deck, csv, ThreadPoolExecutor, component_delta, os
import sys


def change(src, r6, r9, damping, c9):
    for key,v in [('R6 match vp',r6),('R9 pad9 post',r9),('R_L2 pad5 match',damping),('C9 rC9 vp',str(c9)+'p')]:
        assert src.count('\n'+key+' ')==1
        before,after = src.split('\n'+key+' ')
        src = before+'\n'+key+' '+str(v)+'\n'+after.split('\n',1)[1]
    return src


def screen(param):
    r,t,q,z,method,step = param
    s = change(deck,*r)
    return [*r,*probe((t,q,z,method),step,s,True)]


def jobs():
    start = (75,4.7,22,2.2)
    for method in ('trap','gear'):
        for step in (5,2):
            yield start,0,'nom',48,method,step
    for r in [start,(68,4.7,22,2.2),(82,4.7,22,2.2),(75,2.2,22,2.2),
              (75,4.7,20,2.2),(75,4.7,24,2.2),(75,4.7,22,1.5),(75,4.7,22,3.3),
              (68,3.3,20,2.2),(82,6.8,22,2.2),(75,6.8,20,2.2),(75,2.2,24,2.2)]:
        for t,q,z in [(0,'nom',48),(70,'slow',52),(25,'nom',50)]:
            yield r,t,q,z,'gear',10


def run(name,items):
    with ThreadPoolExecutor(int(os.getenv('STABLE_WORKERS','4'))) as pool,(out/(name+'.csv')).open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('R6 R9 L2 C9 temp Q1 Z0 method step hits drives minimum positive dc amplitude width low'.split())
        for row in pool.map(screen,items):
            w.writerow(row)
            f.flush()
            print(*row[:11],*row[-3:],flush=True)


if __name__=='__main__':
    run('tune',jobs())
