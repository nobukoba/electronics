from model import batch
if __name__=='__main__':
    batch([('loose',7,124.5,5,False,4,40,0,10,.995),
           ('steady',7,124.5,5,False,32,40),('steadyFine',7,124.5,5,False,32,20),
           ('steady20f',7,124.5,5,False,32,40,20)],'longrun.csv')
