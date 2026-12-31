from timing import *
def varied():
    for name,d in cases():
        if not name.startswith('mc'):continue
        d['R2']*=.56
        d['C2']=str(float(d['C2'][:-1])*10/22)+'p'
        for b in [22000,100000]:
            yield str(b)+name,{**d,'R7':d['R7']*b/22000}
if __name__=='__main__':sweepfile('timing_mc.csv',list(varied()))
