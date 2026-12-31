from timing_mc import *
def tests():
    opt=dict(R2=560,C2='10p',R7=47000)
    for name,d in list(cases())[:13]:
        yield ('traceY1' if name=='fine' else name),{**opt,**d}
    for name,cap in [('short','7p'),('late','13p')]:yield name,{**opt,'C2':cap}
    yield 'long',{**opt,'long':1}
    yield 'dual',{**opt,'dual':1}
    yield 'open',{**opt,'R12':'1G'}
    for name,d in varied():
        if name.startswith('100000'):
            yield name[6:],{**d,'R7':d['R7']*.47}
if __name__=='__main__':sweepfile('timing_y1.csv',list(tests()))
