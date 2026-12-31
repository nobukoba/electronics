"""Long interruptions including a rapidly discharged supply. Record ref clamp current."""
import vbus as b,csv,numpy as np
from pathlib import Path
def monitor(net,analysis,names):
    global clamp
    r=b.changed(net.replace('Dr ref cmp clamp','Vcl ref rc 0\nDr rc cmp clamp'),analysis,names+' vcl#branch')
    clamp=max(abs(r[-1]))*1000
    return r[:-1]
b.h.run=monitor
with Path(__file__).with_name('guard.csv').open('w',newline='') as fp:
 w=csv.writer(fp,lineterminator='\n')
 w.writerow('event scale high gap_us peak_A switch_A ref_minus_cmp_V ref_clamp_mA'.split())
 for b.scale in (.25,.5,1.2):
    for high in (0,1):
        for event,gap in [('hold',5000),('reset',5000),('cold',0),('bounce',100)]:
            row=b.h.test('MGQ',gap,1,5.25,.1,.5,b.scale,high,event)
            w.writerow([event,b.scale,high,gap,row[14],row[16],row[18],round(clamp,6)])
