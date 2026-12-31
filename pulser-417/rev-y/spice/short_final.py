from short_check import *
selected5=(68,4.7,22,75,3.9,39,4.7,750,10000)
old=(82,18,10,91,10,43,1,560,22000)
def normal(p,label,cap=5,r=50,tag='nom'):
    return (p[:7],label,tag,cap,r,dict(R2=p[7],R7=p[8]),False)
if __name__=='__main__':
    test('corrected',[job for label in ('seven','lemo','wide') for job in varied5(selected5,label)])
    test('nominal',[normal(selected5,label,cap,r) for label in ('seven','lemo','wide') for cap,r in [(5,50),(5,48),(5,52),(2,50),(0,50),(10,50)]]+[normal(old,'seven')])
    test('extra',[normal(selected5,'seven',tag='fine'),normal(selected5,'lemo',tag='fine')])
    trial(normal(selected5,'seven',tag='long'))
    # Replay the released reference deck with the same local-only model.
    deck=(dest/'Y1S/Y1S.cir').read_text().replace('.include coil68.inc',component(68)[0])
    m=run(('release',{}),netlist=deck)
    assert m is not None and abs(m[0]-800.28548)<.02 and abs(m[1]-3.44356)<.001
