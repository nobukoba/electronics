"""KiCad 10 Python. Derive probe centers and the front-side drawing from the PCB."""
from pathlib import Path
import pcbnew as k,csv,sys
d=Path(__file__).resolve().parent
b=k.LoadBoard(str(d.parent/'pcb/ttl2nim-mgr.kicad_pcb'))
def pt(p):return round(p.x/1e6-89.3,4),round(p.y/1e6-50,4)
xy={}
with open(d.parent/'schematics/connections.csv') as f:
    nets={(p['Reference'],p['Pin']):p['Net'] for p in csv.DictReader(f)}
with open(sys.argv[1],'w',newline='') as fp:
    out=csv.writer(fp)
    for f in b.GetFootprints():
        r=f.GetReference()
        box=f.GetBoundingBox(False,False)
        out.writerow(['body',r,*pt(box.GetOrigin()),*pt(box.GetEnd())])
        for pad in f.Pads():
            n=pad.GetNumber()
            if not n:continue
            assert nets[r,n]==pad.GetNetname()
            if pad.IsOnLayer(k.F_Mask):xy[r,n]=pt(pad.GetPosition())
            bb=pad.GetBoundingBox()
            out.writerow(['pad',r,*pt(bb.GetOrigin()),*pt(bb.GetEnd())])
rows=[]
def add(mark,ref,pin,net,role):
    key=ref,str(pin)
    assert nets[key]==net and key in xy
    x,y=xy[key]
    rows.append([mark,ref,pin,net,x,y,round(50.5-y,4),role])
for i,n in enumerate('VSW VUSB GND VCMP VREF VAMP VNEG GND GND'.split(),1):
    add('TP'+str(i),'TP'+str(i),1,n,'bare')
for i in range(1,5):
    for j,(ref,pin,n) in enumerate([(5,1,'IN'),(5,2,'LP'),(2,1,'Q'),(4,1,'DRV'),(4,2,'NIM')],1):
        add(f'P{i}{j}',f'R{i}{ref}',pin,n+str(i),'signal')
    for a in [1,2,3,4]:
        r=f'C{i}{a}'
        add(r+'.2',r,2,'GND','local_return')
for r,n,p in [('D1','VBUS',2),('C9','VBLOCK',1),('C1','VPUMP',1),('C3','VRAW',1),('C10','CT',1)]:
    add(r+'.'+str(p),r,p,n,'power_pad')
assert len(set(x[0] for x in rows))==len(rows)==50
with open(d/'points.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('mark ref pad net x_left_mm y_top_mm y_bottom_mm role'.split())
    w.writerows(rows)
print('50 locations checked')
