from y3_trials import *
def choices():
    for h,d,x,m,rc in [(18,24,1000,30,180),(18,24,1000,30,120),(18,24,0,30,150),(18,24,0,30,180),(18,24,0,30,330),(22,22,1000,30,120),(22,22,0,30,120),(22,24,0,30,150)]:
        for g in (680,750):
            yield (h,82,1,d,x,m,rc,4.7,3300,330,g,100,100,47)
if __name__=='__main__':batch('../Y3/choose.csv',trial,compare(choices()),header)
