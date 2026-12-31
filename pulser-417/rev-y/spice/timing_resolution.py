from timing_y1 import *
def resolutions():
    for k,d in tests():
        if k in ('mc21','mc25'):
            for step in (2,5,10,15):
                yield f'trace{k.upper()}-{step}',dict(d,step=step)
            yield f'keep22-{k}',dict(d,step=2,R7=d['R7']*22/47)
if __name__=='__main__':sweepfile('resolution.csv',list(resolutions()))
