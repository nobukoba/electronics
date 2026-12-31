from short5 import *
def varied5(p,label='seven',quick=True,only=None):
    nh,a,b,c,e,f,g,r2,r7=p
    for tag,_,_,r,_,_,d in jobs(a,b,c,e,f):
        if not tag.startswith('mc') or (only and int(tag[2:]) not in only):continue
        d['R7']*=r7/22000
        d['R2']*=r2/560
        yield (p[:7],label,f'{r2}_{r7}_'+tag,5,r,d,quick)
