from sim import batch
if __name__=='__main__':
    tests={'base':{},'fine':dict(dt=40,tr='3e-5'),'stray':dict(cx='0.1p'),'stray30':dict(cx='0.03p'),'leak':dict(km=.995),'winding':dict(cpar='50p'),'lmin':dict(lp='230.496u'),'lmax':dict(lp='374.556u')}
    batch({n:dict(v,gain=9.827,ms=38) for n,v in tests.items()})
