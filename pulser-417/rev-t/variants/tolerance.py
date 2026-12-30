from test import *
cases=[]
for draw in np.random.default_rng(417).uniform(-1,1,(12,7)):
    for k,v,d in [('RC',rc,[.10,39,.25,1.35,.10,.051,.5]),('RLC',rlc,[.051,39,.25,1.35,.22,1.64,.25])]:
        sample=tuple(np.round(v+draw*d,6))
        for reg in [2.4625,2.5,2.5375]:
            cases.append((k,sample,'direct',10,3,reg,1,.55))
execute('tolerance.csv',cases)
