"""Same 97 cable and interruption scenarios as MGR-TP, with revised capacitors."""
from pathlib import Path
import csv,sys
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'MGQ/spice'))
import hotplug as h
orig=h.run
def changed(net,analysis,names):
    lines=net.splitlines()
    for j,x in enumerate(lines):
        if x.split()[0] in ('C0','C1','C2','C4','C6'):
            assert abs(float(x.split()[-1][:-1])-4.7*scale)<1e-6
            lines[j]=x.rsplit(' ',1)[0]+f' {10*scale}u'
    net='\n'.join(lines).replace('Cr ref 0 5000p','Cr ref 0 14000p')
    assert '14000p' in net
    return orig(net+'\nCtv port 0 12p',analysis,names)
if __name__=='__main__':
    h.run=changed
    with (root/'MGR/spice/vbus.csv').open() as f,Path(__file__).with_name('vbus.csv').open('w',newline='') as g:
        src=csv.reader(f)
        out=csv.writer(g,lineterminator='\n')
        out.writerow(next(src))
        for r in src:
            args=['MGQ',*map(float,r[1:7]),int(r[7]),r[8],int(r[9])]
            scale=args[6]
            row=h.test(*args)
            row[0]='MGR-LN'
            out.writerow(row+['complete'])
            g.flush()
