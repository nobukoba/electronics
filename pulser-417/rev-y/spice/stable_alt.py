from stable import *
def evaluate(label,name,values,ids,full=False):
    p=(*values,750,10000)
    a,k,_,c,r,params,quick=nom(label)
    yield label,(p[:7],k,name,c,r,params,quick),50,10
    for j in varied5(p,label,only=ids):
        a,k,t,c,r,d,quick=j
        for term,z in ([(r,50),(48,52),(52,48)] if full else [(48,52),(52,48)]):
            yield label,(a,k,name+'_'+t.split('_')[-1],c,term,d,quick),z,10
def candidates():
    for c9 in (2.7,3.3,3.9,4.7):
        for c12 in (3.3,3.9,4.7,5.6):
            yield (68,4.7,22,75,c9,39,c12)
    for a,b in [(6.8,20),(8.2,18),(12,15),(2.2,24),(3.3,24),(5.1,22),(3.9,22)]:
        yield (68,a,b,75,3.9,39,4.7)
def compare(name,choices,ids,full=False,label='seven'):
    with (out/(name+'-values.csv')).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('id nH R9 L2 R6 C9 C10 C12'.split())
        for i,p in enumerate(choices):w.writerow([f'p{i}',*p])
    batch(name,[job for i,p in enumerate(choices) for job in evaluate(label,f'p{i}',p,ids,full)])
def c9(c):return (68,4.7,22,75,c,39,4.7)
def refine():
    compare('refine',[c9(c) for c in (1.5,1.8,2.2,2.7,3.3)],[1,3,7,9,13,18,20,28,35])

def validate(label,c=2.2):
    from stable_stress import extremes
    # Substitute just the C9 nominal, retaining its additive tolerance.
    def replace_c9(job):
        p,k,tag,cap,r,d,quick=job
        d=d.copy()
        if 'C9' in d:d['C9']=str(float(d['C9'][:-1])-3.9+c)+'p'
        return c9(c),k,tag,cap,r,d,quick
    tasks=[(label,replace_c9(j),z,step) for _,j,z,step in loadcases(label)]
    tasks+=[(label,replace_c9(j),z,step) for _,j,z,step in extremes(label)]
    tasks+=[(label,replace_c9(nom(label)),50,k) for k in (5,2,1)]
    batch('alt-guard-'+label,tasks)
def paired_alt(label,c=2.2):
    compare('alt-'+label,[c9(c)],None,True,label)

if __name__=='__main__':
    compare('select',list(candidates()),[3,7,18])
    refine()
    for label in ('seven','lemo','grid20_760','grid20_890','wide'):
        paired_alt(label)
    validate('seven')
