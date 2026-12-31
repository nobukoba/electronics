"""Window and Yee mesh sensitivity for the Y1S seven-port reduction."""
from stable import out, np, csv, sys, paired, batch, nom, loadcases
from multi_fit import extract, freq, synth, em, source, re
def read(h):
    with np.load(em/f'seven{h}.npz') as z:raw=z['raw']
    assert raw.shape[1]==51 and np.isfinite(raw).all()
    t=raw[:,0]
    assert np.allclose(np.diff(t),.54*h/.299792458)
    assert 1019<t[-1]<1020 and .54 < 1/np.sqrt(3)
    return raw
def make(h,stop):
    raw=read(h)
    S=extract(raw,7,stop)
    inc,fit=synth(S,7)
    assert np.max(np.linalg.svd(fit,compute_uv=False))<1.000001
    deck=source.split('* 50 ohm S fit')[0]+inc+'Tcable'+source.split('Tcable')[1]
    deck=re.sub(r'(?m)^C(?:pcb[0-4]|couple[0-4][0-4]) .*\n','',deck)
    name=f'grid{round(h*100):02}_{stop}'
    (out/(name+'.cir')).write_text('* Y1M starting values, apply stable.py Y1S overrides: '+name+'\n'+deck)
    return name,S,fit
def checks(h):
    raw=read(h)
    t=raw[:,0]
    print(h,'ps per step',t[1],'Vmax',abs(raw[:,2:]).max(),'last 150 ps Vmax',abs(raw[t>870,2:]).max(),flush=True)
    # Outgoing waves summed over seven 50 ohm ports, one incident wave.
    # Finite-window energy ratios do not establish pointwise passivity.
    with (out/f'energy{round(h*100)}.csv').open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['drive','dt_ps','peak_out_wave_V','energy_ratio','last150ps_ratio'])
        src=raw[:,1]
        for i in range(7):
            b=2*raw[:,2+7*i:2+7*(i+1)]
            b[:,i]-=src
            w.writerow([i+1,t[1],np.max(abs(b)),np.sum(b*b)/np.sum(src*src),
                        np.sum(b[t>870]**2)/np.sum(src*src)])
    full=extract(raw,7,1020)
    ref=extract(read(.2),7,1020)
    with (out/f'em{round(100*h)}.csv').open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('model GHz reciprocity sigma_raw sigma_fit window_delta mesh_delta_full S21_mesh_delta_full fit_error S21_error'.split())
        for stop in [760,890,1020]:
            name,S,fit=make(h,stop)
            for limit in (.5,1,2,3):
                mask=freq<=limit*1e9
                maxabs=lambda a:np.max(np.abs(a[mask]))
                sig=lambda a:np.max(np.linalg.svd(a[mask],compute_uv=False))
                w.writerow([name,limit,*np.round([maxabs(S-S.transpose(0,2,1)),sig(S),sig(fit),maxabs(S-full),maxabs(full-ref),maxabs(full[:,1,0]-ref[:,1,0]),maxabs(S-fit),maxabs(S[:,1,0]-fit[:,1,0])],9)])
    return [f'grid{round(100*h)}_{stop}' for stop in (760,890,1020)]
if __name__=='__main__':
    for h in map(float,sys.argv[1:]):
        labels=checks(h)
        batch(f'paired{round(100*h)}',paired(labels))
        batch(f'step{round(100*h)}',[(label,nom(label),50,k) for label in labels for k in [5,2,1]])
        if h==.16:batch('loads16',loadcases(labels[-1]))
