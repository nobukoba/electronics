from timing_mc import *
def tests():
    opt=dict(R2=560,C2='6.8p',R7=100000)
    for name,d in list(cases())[:13]:
        yield ('trace68' if name=='fine' else name),{**opt,**d}
    for name,cap in [('short','4p'),('late','10p')]:yield name,{**opt,'C2':cap}
    yield 'long',{**opt,'long':1}
    yield 'dual',{**opt,'dual':1}
    yield 'open',{**opt,'R12':'1G'}
    for name,d in varied():
        if name.startswith('100000'):
            yield name[6:],{**d,'C2':str(6.8+(float(d['C2'][:-1])-10)*.5)+'p'}
if __name__=='__main__':sweepfile('timing_68.csv',list(tests()))
