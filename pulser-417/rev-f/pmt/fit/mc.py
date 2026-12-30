from fit import *
from numpy.random import default_rng
best=np.loadtxt(D/'search.csv',delimiter=',',skiprows=1,max_rows=1)[:4]
assert np.allclose(best,[.1,560,51,82]),'Review BOM if optimum changes'
nom=case(*best)
a,tr=run([case(),nom],5)
save('nominal.csv','build '+fields,[[n,*r] for n,r in zip(['initial','selected'],a)])
print(a,flush=True)
pv=np.round(np.arange(2.7,3.201,.025),3)
sweep,_=run([dict(nom,BAT=v) for v in pv],10)
save('battery.csv','volts '+fields,[[v,*s] for v,s in zip(pv,sweep)])
# Independent uniform tolerances. R2 models jumper+trace, not a 1% resistor.
values=dict(R2=.1,R5=560,R6=51,C9=82e-12,R3=105e3,R4=105e3,C6=1e-9,C7=4.7e-9)
delta=dict(R2=.09,R5=5.6,R6=.51,C9=4.1e-12,R3=1050,R4=1050,C6=.05e-9,C7=.47e-9)
logic=dict(TPD=(3.5e-9,1e-9),VTFR=(.56,.06),RON=(16,6))
def draw(u,v=3):
    return dict(BAT=v,**{k:m+delta[k]*z for (k,m),z in zip(values.items(),u)})
rng=default_rng(417)
N=1000
parts=[draw(x) for x in rng.uniform(-1,1,(N,8))]
both=[dict(row,BAT=v) for row,v in zip(parts,rng.uniform(2.7,3.2,N))]
stress=[dict(row,**{k:m+z*d for (k,(m,d)),z in zip(logic.items(),x)}) for row,x in zip(both,rng.uniform(-1,1,(N,3)))]
corner=[draw(x,v) for x in itertools.product([-1,1],repeat=8) for v in (2.7,3.2)]
summary=[]
for name,rows in [('passives',parts),('mixed',both),('logic_stress',stress),('corners',corner)]:
    result,t=run(rows)
    print(name,len(rows),np.percentile(result[:,:2],[0,5,50,95,100],axis=0),flush=True)
    for q in [0,5,50,95,100]:
        summary.append([name,q,*np.percentile(result,q,axis=0)])
    if name=='mixed':
        save('profiles.csv','ns target_mV initial_mV selected_mV p05_mV p95_mV',zip(grid,-goal,-tr[0],-tr[1],*np.percentile(-t,[5,95],axis=0)))
    with (D/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(list(rows[0])+fields.split())
        for u,y in zip(rows,result):w.writerow([f'{v:.8g}' for v in list(u.values())+list(y)])
save('summary.csv','case percentile '+fields,summary)
params={**values,**{k:m for k,(m,d) in logic.items()},'BAT':2.95}
spans={**delta,**{k:d for k,(m,d) in logic.items()},'BAT':.25}
a,_=run([{**nom,k:x+d*spans[k]} for k,x in params.items() for d in [-1,1]],5)
save('sensitivity.csv','parameter end '+fields,[[k,z,*r] for (k,z),r in zip(itertools.product(params,['low','high']),a)])
