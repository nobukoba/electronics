"""Shared millimetre geometry, hypothetical layout. Origin front left bottom."""
from pathlib import Path
root=Path(__file__).resolve().parent
cache=root.parents[1]/'.local'/'em-f'
ports={'acin':(84,84),'hv':(132,64),'mon':(80,60),'drv':(52,88),'fb':(52,64)}
# (label, min, max). PEC sheets; FR4 and case use separate volumes.
def model(shield):
    parts=[]
    def box(n,a,b):parts.append((n,a,b))
    box('return',(12,52,8),(148,116,8))
    for n,x,y,X,Y in [('drv',36,84,60,92),('acin',80,76,88,100),
        ('a',96,96,104,104),('b',96,80,104,88),('c',112,96,120,104),
        ('d',112,80,120,88),('e',128,96,136,104),('raw',140,80,148,92),
        ('mid',140,60,148,72),('hv',128,56,136,72),
        ('fb',44,60,60,68),('mon',68,56,84,64),('ov',24,60,36,68),
        ('bus',16,96,40,104)]:
        box(n,(x,y,12),(X,Y,12))
    for n,x in [('mon',80),('hv',132)]:
        box(n,(x-2,56,12),(x+2,56,28))
        box(n,(x-2,0,28),(x+2,56,28))
        for dx in [-10,10]:box('return',(x+dx,0,16),(x+dx,12,40))
        for z in [16,40]:box('return',(x-10,0,z),(x+10,12,z))
        box('return',(x-10,12,8),(x-6,56,8))
        box('return',(x-10,12,8),(x-6,12,16))
    if shield:box('return',(108,52,8),(108,112,40))
    return parts
def media():
    yield 'FR4',4.2,(8,52,8),(152,116,12)
    for j,L in enumerate([160,120,56]):
        for a in [0,L-4]:
            lo=[0,0,0];hi=[160,120,56];lo[j]=a;hi[j]=a+4
            yield 'case',3.0,tuple(lo),tuple(hi)
    yield 'case',3.0,(100,4,4),(104,52,52)
