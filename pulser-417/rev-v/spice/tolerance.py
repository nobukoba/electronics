from verify import *
delta=np.array([0,220,.5,1.35,.22,1.64,.5,1.35,10,.5,0,0,0])
cases=[]
for draw in np.random.default_rng(417).uniform(-1,1,(12,len(delta))):
    v=tuple(np.round(nom+delta*draw,6))
    for reg in [2.4625,2.5,2.5375]:
        cases.append(('test',v,'direct',10,3,reg,1,.55))
verify('tolerance.csv',cases)
