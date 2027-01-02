"""KiCad 10 Python, run here. Conservative plan boxes in mm including graphic stroke."""
import pcbnew as k, math
from pathlib import Path
b=k.LoadBoard('sg32.kicad_pcb')
def bounds(items):
    rs=[g.GetBoundingBox() for g in items]
    if rs:
        return tuple(round(op(fn(r) for r in rs)/1e6-off,6) for op,fn,off in
          [(min,lambda r:r.GetLeft(),100),(min,lambda r:r.GetTop(),60),
           (max,lambda r:r.GetRight(),100),(max,lambda r:r.GetBottom(),60)])
def dist(a,b):
    return math.hypot(*(max(0,a[i]-b[i+2],b[i]-a[i+2]) for i in range(2)))
items={}
for f in b.GetFootprints():
    ref=f.GetReference()
    if ref.startswith('H'):continue
    pads=bounds(f.Pads())
    if not pads:continue
    for label,rect in [('pads',pads),('fab',bounds(g for g in f.GraphicalItems() if g.GetLayer()==k.F_Fab and isinstance(g,k.PCB_SHAPE)))]:
        if rect:items[ref,label]=rect
log=[]
for j in ('J2','J3'):
    for label in ['fab','pads']:
        a=items[j,label]
        log.append(f'{j} {label} {a}')
        for kind in ['fab','pads']:
            order=sorted((round(dist(a,r),4),ref,r) for (ref,t),r in items.items() if ref!=j and t==kind)
            log.append(f'  to {kind} {order[:3]}')
for x in [4,71]:
    for y in [4,46]:
        order=sorted((round(dist((x,y,x,y),a)-2.65,4),ref,label) for (ref,label),a in items.items())
        log.append(f'post {x} {y} {order[:3]}')
log.append('pad groups without Fab '+str([r for r,t in items if (r,'fab') not in items]))
Path('clearance.txt').write_text('\n'.join(log)+'\n')
print('\n'.join(log))
