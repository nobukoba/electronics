from receiver_stress import stress,report
if __name__=='__main__':
    tag,_,cap,term,z,_,d=next(x for x in stress() if x[0]=='mc31')
    report([(tag,l,cap,term,z,dt,d) for l in (.5,1) for dt in (1,2,5)],'limit')
