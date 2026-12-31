from timing import *
def tests():
    yield 'traceOriginal',dict(step=2)
    for b in [22000,100000]:
        opt=dict(R2=560,C2='10p',R7=b)
        for label,v in list(cases())[:13]:
            yield ('trace' if label=='fine' else '')+str(b)+label,{**opt,**v}
        for k,v in [('short',dict(C2='7p')),('late',dict(C2='13p')),('long',dict(long=1)),('dual',dict(dual=1)),('scope',dict()),('bias',dict(R12='1G'))]:
            if k=='scope':continue
            yield str(b)+k,{**opt,**v}
if __name__=='__main__':sweepfile('timing_check.csv',list(tests()))
