from y2_validate import *
def test(job):
    case,l=job
    s=circuit(0,l,-1,'nom',0)
    if case=='open':
        s=re.sub(r'(?m)^L?R13 .*\n','',s)
    if case=='short':
        s=s.replace('R13 pz out 8.2','R13 pz out .001')
    if case=='C10only':
        s=s.replace('C7 rC7 out 0.68n','C7 rC7 out 100n')
        s=re.sub(r'(?m)^L?R13 .*\n','',s)
        assert 'C7 rC7 out 100n' in s
    if case=='R7':
        s=s.replace('R7 pin vp 100000.0','R7 pin vp 5600')
    if case=='Y1F':s=build(ref,l)
    if case=='Rx_same_R9':s=circuit(1,l,-1,'nom',0)
    t,y,*_=probe((25,'nom',50,'gear'),10,s,False,'wave')
    return [case,l,*metrics(t,y)]
if __name__=='__main__':
    s=circuit(0,1,-1,'nom',0)
    s=s.split('L1 ac sk0')[0]+'.include coil56.inc\nLpad5'+s.split('Lpad5')[1]
    assert 'Rskin' not in s
    (out/'Y2.cir').write_text(s.replace('68NG','56NG').replace('Rev Y1G','Rev Y2'))
    batch('controls.csv',test,[(k,l) for k in ('Y1F','R7','open','short','C10only','Y2','Rx_same_R9') for l in (1,3)],'case length '+fields+' v25 v100 tail absolute late')
