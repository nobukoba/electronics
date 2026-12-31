from match import *
def jobs(a,b,c,e,f):
    for tag,l,cap,r,z,step,d in stress():
        if l!=1:continue
        if tag.startswith('mc'):
            for k,x in [('R9',a/47),('R_L2',b/10),('R6',c/3900)]:d[k]*=x
            d['C10']=str(float(d['C10'][:-1])*f/27)+'p'
            d['C9']=str((float(d['C9'][:-1])-6.8)*(2 if e==10 else 1)+e)+'p'
        yield tag,l,cap,r,z,step,d
def net(a,b,c,e,f):
    return circuit.replace('pad9 post 47',f'pad9 post {a}').replace('pad5 match 10',f'pad5 match {b}').replace('match vp 3900',f'match vp {c}').replace('rC9 vp 6.8p',f'rC9 vp {e}p').replace('rC10 ac 27p',f'rC10 ac {f}p').replace('Rev Y1K','Rev Y1M')
selected=(20,10,130,10,33)
def check(folder,p):
    rx.dest=folder
    rx.circuit=net(*p)
    report(list(jobs(*p)),'stress')
    report([j for j in cases() if j[1]==1],'grid')
if __name__=='__main__':
    if '--alternatives' in sys.argv:
        check(out/'trial24',(24,10,150,6.8,33))
        check(out/'trial22',(22,10,130,10,36))
    else:check(out/'Y1M',selected)
