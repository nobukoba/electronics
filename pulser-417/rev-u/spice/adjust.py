from test import *
opts=[(a,b,1,27,18,j,3.9) for a,j in [(3.9,2.2),(5.1,1),(2.2,3.9)] for b in (6800,8200,10000,15000)]
execute('adjust.csv',[('RC',v,'direct',2,3,2.5,1,.55) for v in opts])
