"""DC sensitivity only. TLV62569P Table 6.5, DS189 Tables 2/11."""
from drop import calc,read,root,csv
import itertools
def rows(file):
    with (root/file).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
nets={(r['ref'],r['pad']):r['net'] for r in rows('schematics/connections.csv')}
parts={r:t['Comment'] for t in rows('assembly/BOM-A-DRAFT.csv') for r in t['Designator'].split(',')}
def kohm(r):
    a,b=parts[r].split()[0].split('k')
    return float(a+'.'+b)
def audit():
    tracks=read('rails')
    for i,(rail,minimum,maximum) in enumerate([('1V0',.95,1.05),('1V8',1.71,1.89),('2V5',2.375,2.625)],1):
        hi,lo='R'+str(16+3*i),'R'+str(17+3*i)
        u='U'+str(3+i)
        fb='FB'+str(i)
        assert parts[u]=='TLV62569PDDCR'
        assert nets[u,'6']==nets[hi,'1']==nets[lo,'2']==fb
        assert nets[hi,'2']==rail and nets[lo,'1']=='GND'
        assert nets[u,'1']==['EXT5','PG1','PG2'][i-1]
        if i<3:
            pull='R'+str(18+3*i)
            assert nets[u,'5']==nets[pull,'1']=='PG'+str(i)
            assert nets[pull,'2']==['EXT5','1V8'][i-1] and kohm(pull)==10
        drops=calc(rail,'L'+str(i),'U1',tracks,sense=hi)
        assert len(drops)==[13,4,8][i-1]
        worst=max(drops,key=drops.get)
        # Rounded vectorless XC7S15 post-route estimates in power-review.md.
        estimate=[.043,.069,.460][i-1]
        for tol,load in itertools.product([.01,.001],[0,estimate,.25,.5,1]):
            corners=[ref*(1+kohm(hi)*(1+a)/kohm(lo)/(1+b))-load*r/1000
                     for ref,a,b,r in itertools.product([.588,.612],[-tol,tol],[-tol,tol],drops.values())]
            yield [rail,hi,lo,worst,round(drops[worst],4),tol*100,round(load*1000),
                   round(min(corners),6),round(max(corners),6),
                   round(1000*(min(corners)-minimum),3),round(1000*(maximum-max(corners)),3)]
if __name__=='__main__':
    result=list(audit())
    with (root/'pcb/dc-corners.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('rail top bottom worst_ball tap_to_ball_mOhm tolerance_pct load_mA min_V max_V lower_margin_mV upper_margin_mV'.split())
        w.writerows(result)
