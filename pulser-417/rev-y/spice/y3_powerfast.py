from y3_repeat15 import *
def reduced(s,**kwargs):
    return accelerated(s.replace('reltol=.001','reltol=.003 trtol=7'),**kwargs)
pw.simulate=reduced
if __name__=='__main__':
    save('pfast.csv','power.csv',safe,[(v,r,25,10,'verify') for v,r in ((3.2,10),(3,15))])
