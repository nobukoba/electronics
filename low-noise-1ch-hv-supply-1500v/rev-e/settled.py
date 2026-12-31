from sim import batch
if __name__=='__main__':
    t=dict(ms=105,gain=9.827)
    batch(dict(endbase=t,endfine=dict(t,dt=40,tr='3e-5'),endstray=dict(t,cx='0.1p'),endstray30=dict(t,cx='0.03p'),endcold=dict(ms=230,init=0,ramp='45m'),endopen=dict(ms=230,init=0,ramp='45m',load='1t')))
