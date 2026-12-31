from y3 import *
def options(short=False):
    for c in (75,82,91,100):
        for r14,r6,d in [(27,1000,22),(30,330,22),(30,470,22),(30,680,22),(30,1000,22),(30,1000,24),(27,1000,24),(27,4700,24),(30,470,24),(33,270,22)]:
            for dam in (82,100,120,150,180):
                for pz,cap in [(4.7,4700),(4.7,2200),(3.3,4700),(3.3,2200),(2.2,4700),(2.2,2200),(1,4700)]:
                    yield (18 if short else 22),c,1,d,r6,r14,dam,pz,cap,330,(797 if short else 727),100,100,0
if __name__=='__main__':save('match18',options(True)) if '--18' in sys.argv else save('match',options())
