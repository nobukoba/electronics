from sweep import *
import os,subprocess,tempfile
nom=case(470,56,10,5.6,8.2)
a,tr=f.run([nom],5)
f.save('metrics.csv','name '+f.fields,[['RevF',*old[0][0]],['RevG',*a[0]]])
f.save('traces.csv','ns PM4_mV RevF_mV RevG_mV',zip(f.grid,-f.goal,-old[1][0],-tr[0]))
print('nominal',f.ref,a,flush=True)
rng=np.random.default_rng(417)
parts=dict(R2=(1e3,10),R5=(470,4.7),R6=(56,.56),R7=(22000,220),C2=(22e-12,1.1e-12),C7=(4.7e-9,.47e-9),C9=(10e-12,.5e-12),C10=(5.6e-12,.25e-12),C11=(8.2e-12,.25e-12),R3=(105e3,1050),R4=(105e3,1050),C6=(1e-9,.05e-9))
set1=[{k:x+d*z for (k,(x,d)),z in zip(parts.items(),row)} for row in rng.uniform(-1,1,(1000,len(parts)))]
set2=[dict(row,BAT=b) for row,b in zip(set1,rng.uniform(2.7,3.2,1000))]
stats=[]
for label,rows in [('passives',set1),('mixed',set2)]:
    vals,t=f.run(rows)
    for q in [0,5,50,95,100]:
        stats.append([label,q,*np.percentile(vals,q,axis=0)])
    print(label,np.percentile(vals,[5,95],axis=0),flush=True)
f.save('spread.csv','case percentile '+f.fields,stats)
rows=[dict(BAT=b) for b in np.round(np.arange(2.7,3.21,.05),2)]
vals,_=f.run(rows,5)
f.save('battery.csv','V '+f.fields,[[r['BAT'],*a] for r,a in zip(rows,vals)])
# Stress hypothetical sink current, parasitic capacitance and input slew independently.
base=f.src
output=[]
for lim in (16,24,32,48):
    f.src=base.replace('0.024',str(lim/1000))
    rows=[dict(Cdrv=c*1e-12,Cslew=s*1e-12) for c,s in itertools.product([2,4,6],[2,4,6])]
    vals,_=f.run(rows,5)
    output.extend([[lim,r['Cdrv']*1e12,r['Cslew']*1e12,*a] for r,a in zip(rows,vals)])
f.save('driver.csv','sink_mA Cdrv_pF Cslew_pF '+f.fields,output)
