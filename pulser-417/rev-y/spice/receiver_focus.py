"""Additional runs for the first re-crossing region and large reflections."""
from receiver_test import *
def focus():
    for cap in [1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9]:
        yield 'focus',1,cap,50,50,5,{}
    for cap in (0,2,5):
        for length in (.75,1.25,1.75,2.5):
            yield 'length',length,cap,50,50,10,{}
    for length,cap,r in [(3,10,52),(2,10,52),(1,2,52),(1,1,52),(1,1,50),(.5,2,50)]:
        yield 'verify',length,cap,r,50,5,{}
if __name__=='__main__':report(list(focus()),'focus')
