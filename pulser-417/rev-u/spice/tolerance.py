from test import *
cases=[]
for draw in np.random.default_rng(417).uniform(-1,1,(12,8)):
    for k,v,d in [('RC',rc+(6.8,),[.051,220,.25,1.35,.18,.01,.25,.25]),('RLC',rlc,[.051,39,.25,1.35,.22,1.64,.25])]:
        sample=tuple(np.round(v+draw[:len(v)]*d,6))
        for reg in [2.4625,2.5,2.5375]:
            cases.append((k,sample,'direct',10,3,reg,1,.55))
execute('tolerance.csv',cases)
