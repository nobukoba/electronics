from sim import batch
if __name__=='__main__':
    a=dict(ms=125,init=0,ramp='45m')
    batch({'rated':a,'open':dict(a,load='1t'),'light':dict(a,load='10meg'),'lower':dict(a,rail=14.25),'ki350':dict(a,ki=350),'ki350open':dict(a,ki=350,load='1t'),'half':dict(a,dial=0.5),'strong':dict(a,kp=10,ki=950)})
