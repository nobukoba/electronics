"""Evaluate same-footprint tuning without changing released data."""
from fab import *
from fab_tune import change


def adjust(src,r6,r9,damp,c9,c10,c12,r3,r7):
    src=change(src,r6,r9,damp,c9)
    for before,after in [('C10 rC10 ac 39p',f'C10 rC10 ac {c10}p'),
                         ('C12 c12 vp 4.7p',f'C12 c12 vp {c12}p'),
                         ('R3 out 0 100k',f'R3 out 0 {r3}k'),
                         ('R7 pin vp 10000',f'R7 pin vp {r7}k')]:
        assert before in src
        src=src.replace(before,after)
    return src


def test(item):
    design,t,q,z=item
    src=adjust(deck,*design)
    return [*design,*probe((t,q,z,'gear'),10,src,True)]


def candidates():
    for c10,c12,r7 in [(39,4.7,10),(43,4.7,10),(39,5.6,10),(39,3.9,10),
                       (39,4.7,15),(39,4.7,6.8),(43,5.6,10),(43,3.9,10)]:
        yield (68,4.7,22,2.2,c10,c12,470,r7)
    for r9,damp in [(2.2,22),(3.3,20),(4.7,18),(6.8,18),(1,22),(2.2,20)]:
        yield (68,r9,damp,1.5,39,4.7,470,10)


def sweep(name,designs):
    jobs = [(r,t,q,z) for r in designs for t,q,z in
            [(0,'nom',48),(70,'slow',52),(25,'nom',50),(0,'fast',48)]]
    with ThreadPoolExecutor(4) as pool,(out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('R6 R9 L2 C9 C10 C12 R3k R7k temp Q1 Z0 method step hits drives minimum positive dc amplitude width low'.split())
        for row in pool.map(test,jobs):
            w.writerow(row)
            f.flush()


if __name__=='__main__':
    if 'r7' in sys.argv:
        sweep('r7',[(75,4.7,22,2.2,39,4.7,r3,r7)
                    for r3 in (100,470) for r7 in (8.2,6.8,5.6,4.7,3.9)])
    else:
        sweep('second',candidates())
