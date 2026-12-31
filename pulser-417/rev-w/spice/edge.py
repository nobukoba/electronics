from matrix_waves import *
def capture(config):
    sim.s=(base/'matrix.cir').read_text().replace('10p 160n','10p 1u')
    v=nom.copy()
    if config=='swap':v[0],v[4]=18,10
    if config=='short':v[0],v[4],v[-2]=1,6.8,150000
    def analyze(t,a):
        j=np.argmax(a)
        dt=.001
        x=np.arange(-6,16,dt)
        y=np.interp(x,t-t[j],a)
        out=[]
        with (base/('edge-'+config+'.csv')).open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow('GHz peak_abs_mV pre_abs_mV dip_abs_mV reverse_mV return_ps crossings_25mV crossings_50mV'.split())
            for ghz in [0,5,2,1,.5,.25]:
                b=y.copy()
                if ghz:
                    k=1-np.exp(-2*np.pi*ghz*dt)
                    for i in range(1,len(b)):b[i]=b[i-1]+k*(y[i]-b[i-1])
                q=b[:np.argmax(b)+1]
                hi=np.argmax(np.maximum.accumulate(q)-q)
                lo=np.argmax(q[:hi+1])
                w.writerow([ghz,b.max(),q[lo],q[hi],q[lo]-q[hi],hi-lo,*[int(np.sum((q[:-1]<threshold)&(q[1:]>=threshold))) for threshold in (25,50)]])
                if ghz in (0,1):out.append(-b)
        return x,out
    data=[]
    result=test((config,2,72,.003,v),lambda t,a:data.append(analyze(t,a)))
    assert result[15]>71.99
    return data[0]
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        rows=list(pool.map(capture,['W','swap','short']))
    x=rows[0][0]
    take=(x>=-2.6)&(x<-.9)
    np.savetxt(base/'edge.csv',np.column_stack([x]+[arr for _,ys in rows for arr in ys])[take],header='ns,W,W_1GHz,swap,swap_1GHz,short,short_1GHz',delimiter=',',comments='',fmt='%.6f')
