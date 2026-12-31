from field import *
layers=[section(k,'shared-SMA') for k in ('gbl','gtl')]
assert all(n in ('SHIELD','OUT') for layer in layers for n,a,b in layer)
assert any(n=='OUT' and abs(b-a-1.3)<1e-6 for n,a,b in layers[1])
def merge(layer):
    out=[]
    for n,a,b in sorted(layer,key=lambda r:r[1]):
        if out and a<=out[-1][2]+1e-6:
            assert n==out[-1][0]
            out[-1]=(n,out[-1][1],max(b,out[-1][2]))
        else:out.append((n,a,b))
    return out
layers=list(map(merge,layers))
print(layers)
with (here/'shared.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('mesh_parameter_mm boundary_mm core_mm er C_pF_mm L_nH_mm Z_ohm delay_ps_mm'.split())
    for h in [.02,.01,.005]:
        L=1/(299792458**2*solve(layers,1,h)[0])
        for er in ([4.0,4.3,4.6] if h==.005 else [4.3]):
            c=solve(layers,er,h)[0]
            w.writerow(np.round([h,8,1.53,er,c*1e9,L*1e6,(L/c)**.5,(L*c)**.5*1e9],7))
