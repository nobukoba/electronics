"""Localize the very short repeated half-rail transition in case mc01."""
from fab import component_delta,deck,np,out,probe,csv,ThreadPoolExecutor,re


def test(args):
    case,step,method,loss,cp = args
    src = component_delta(deck,case)
    src = re.sub(r'(?m)^R7 pin vp (\S+)',lambda m:'R7 pin vp '+str(float(m[1])*.56),src)
    if loss:
        src = src.replace('Lu bond outg',f'Rbond bond lossy {loss}\nLu lossy outg')
    if cp:
        src = src.replace('Vg logic bond',f'Cpkg logic 0 {cp}p\nVg logic bond')
    t,v,u,rail,be,i,rb = probe(((0,25,70)[case%3],'nom',52,method),step,src,True,'internal')
    def count(signal):
        return int(np.count_nonzero((signal[1:]>=0)&(signal[:-1]<0)))
    crossings = count(u-rail/2)
    edges = t[:-1][np.diff(u>=rail/2)]
    sel = (t>=edges[0])&(t<=edges[0]+.08)
    return [*args,crossings,count(rb-rail/2),count(be-500),count(i-5),count(-10-v),
            round(float(max(i)),5),round(float(min(v)),5),round(float(np.ptp(be[sel])),6)]


if __name__=='__main__':
    jobs = [(1,step,method,r,c) for step,method in [(10,'gear'),(2,'gear'),(2,'trap')]
            for r,c in [(0,0),(.1,0),(.1,.3),(.1,1)]]
    jobs += [(i,10,'gear',0,0) for i in (2,7,9,13,14,15,16,17,24,28,33,34)]
    with ThreadPoolExecutor(3) as pool,(out/'internal.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('mc requested_ps method R_ohm C_pF logic_half rb_half Vbe500mV Ic5mA hits max_Ic_mA min_v_mV Vbe_span80ps_mV'.split())
        for r in pool.map(test,jobs):
            w.writerow(r)
            f.flush()
