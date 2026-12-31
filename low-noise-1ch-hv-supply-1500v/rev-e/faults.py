from sim import batch
if __name__=='__main__':
    tests=dict(release0=dict(ms=7,release='3m',protect=0),
               release1=dict(ms=7,release='3m'),
               releaseD=dict(ms=7,release='3m',dump='1meg'),
               releaseLo=dict(ms=7,release='3m',vtrip=1.495),
               releaseHi=dict(ms=7,release='3m',vtrip=1.505),
               fbopen=dict(ms=7,fault='3m'),
               fbopen0=dict(ms=7,fault='3m',protect=0),
               fbopenD=dict(ms=7,fault='3m',dump='1meg'))
    batch({k:dict(v,gain=9.827) for k,v in tests.items()})
