"""Negative discriminator crossings, ns and mV. Reset required after every hit."""
import numpy as np
levels=[5,10,15,20,30,50,100]
def edge(t,y,j,level):
    return t[j]+(level-y[j])*(t[j+1]-t[j])/(y[j+1]-y[j])
def events(t,y,mv,hys=0):
    # Leading-edge discriminator: falling at -mv, reset at -mv+hys.
    low=np.flatnonzero((y[:-1]>-mv)&(y[1:]<=-mv))
    # An isolated sample exactly at the trip level is a zero-duration
    # touch with zero hysteresis. Include its outgoing segment as a reset.
    reset=-mv+hys
    high=np.flatnonzero(((y[:-1]<reset)&(y[1:]>=reset))|
                        ((y[:-1]==reset)&(y[1:]>reset)))
    stop=-1
    out=[]
    for j in low:
        if j<=stop:continue
        a=edge(t,y,j,-mv)
        n=np.searchsorted(high,j+1)
        if n==len(high):raise ValueError('no reset')
        stop=high[n]
        out.append((a,edge(t,y,stop,-mv+hys)-a,float(y[j+1:stop+1].min())))
    return out
