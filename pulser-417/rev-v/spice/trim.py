from opt import *
opts=[(0,22000,10,27,r,82,10,27,rd,10) for r,rd in itertools.product([18,20,22,24,27],[470,680,820,1000,1500,2200,1e6])]
sweep('trim.csv',opts,5)
