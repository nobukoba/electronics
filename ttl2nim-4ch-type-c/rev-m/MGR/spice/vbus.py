"""Recheck the MGQ supply scenarios with D10 below breakdown."""
from pathlib import Path
import csv,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'MGQ/spice'))
import hotplug as h
original=h.run
def with_tvs(net,analysis,names):
    return original(net+'\nCtv port 0 12p',analysis,names)
h.run=with_tvs
with (here.parents[1]/'MGQ/spice/hotplug.csv').open() as f, (here/'vbus.csv').open('w',newline='') as g:
    src=csv.reader(f)
    out=csv.writer(g,lineterminator='\n')
    out.writerow(next(src))
    for r in src:
        if r[0]!='MGQ':continue
        args=[r[0],*map(float,r[1:7]),int(r[7]),r[8],int(r[9])]
        try:
            data=h.test(*args)
            data[0]='MGR'
            out.writerow(data+['complete'])
        except Exception as err:
            out.writerow(['MGR',*r[1:10],*['']*(len(r)-11),repr(err)])
