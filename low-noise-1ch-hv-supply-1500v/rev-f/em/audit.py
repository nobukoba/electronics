from geometry import *
import csv,numpy as np,re
def write(file,header,data):
    with (root/file).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n');w.writerow(header.split());w.writerows(data)
checks=[];progress=[];pairs=[]
def record(path,d):
    log=path.with_suffix('.log').read_text(errors='replace')
    last=re.findall(r'Energy:.*?\((.*?)dB\)',log)
    done=re.findall(r'reached after (\d+) timesteps \((.*?)dB\)',log)
    n=re.findall(r'Time for (\d+) iterations',log)
    progress.append([path.name,*d['axes'],n[-1] if n else '',int(bool(done)),done[-1][1] if done else (last[-1].replace(' ','') if last else 'NA')])
for kind,step,pad in [('w',4,24),('w',2,24),('p',4,40),('p',2,24)]:
    for g in range(2):
        prefix=f'{kind}{step}-{g}'
        paths=[cache/f'{prefix}-{i}-{pad}' for i in range(5)]
        a=[np.load(path.with_suffix('.npz')) for path in paths]
        freq=a[0]['frequency']
        S=np.stack([x['s'].T for x in a],axis=2)
        assert S.shape==(len(freq),5,5) and np.isfinite(S).all()
        for path,d in zip(paths,a):
            record(path,d)
        with (root/(prefix+'.s5p')).open('w') as f:
            print('! Model only. Ports:',*ports,file=f)
            print('# Hz S RI R 50',file=f)
            for freq0,m in zip(freq,S):
                sigma=np.linalg.svd(m,compute_uv=False)[0]
                checks.append([prefix,freq0/1e6,sigma,abs(m-m.T).max(),int(sigma<=1.000001)])
                for i,row in enumerate(m):
                    for j in (0,4):
                        lead=str(int(freq0)) if i==0 and j==0 else ' '
                        print(lead,*[f'{p:.10e}' for z in row[j:j+4] for p in (z.real,z.imag)],file=f)
                pairs.append([prefix,freq0/1e6,*[round(20*np.log10(abs(v)),4) for v in m[1:,0]]])
for g in range(2):
    path=cache/f'w4-{g}-0-40'
    a=np.load(path.with_suffix('.npz'))
    record(path,a)
    for freq0,row in zip(a['frequency'],a['s'].T):
        pairs.append([path.name,freq0/1e6,*[round(20*np.log10(abs(v)),4) for v in row[1:]]])
write('passivity.csv','model MHz sigma_max max_reciprocity_error passive',checks)
write('decay.csv','run Nx Ny Nz timesteps reached_minus60dB last_reported_dB',progress)
write('coupling.csv','model MHz HV_dB MON_dB DRV_dB FB_dB',pairs)
write('conductors.csv','guard net x1 y1 z1 x2 y2 z2',[[g,n,*a,*b] for g in [0,1] for n,a,b in model(g)])
write('ports.csv','number net x y z_start z_stop ohm',[[i,n,x,y,8,12,50] for i,(n,(x,y)) in enumerate(ports.items(),1)])
for key in sorted({r[0] for r in checks}):
    q=[r for r in checks if r[0]==key]
    print(key,'sigma',max(r[2] for r in q),'reciprocity',max(r[3] for r in q),'100 MHz',[r for r in pairs if r[0]==key and r[1]==100])
