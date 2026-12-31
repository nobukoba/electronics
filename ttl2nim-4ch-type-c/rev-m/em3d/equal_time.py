from pathlib import Path
import csv,re,numpy as np
exec(Path('measure.py').read_text(encoding='utf-8-sig').split("if __name__")[0])
with open('equal_time.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow('source group upper_MHz run duration_ns receiver peak_MHz peak_dB'.split())
    for q in (3,12):
        j=q-1
        series={m:traces(m+str(q)) for m in ['full','fine','bare']}
        cutoff=min(u[0,-1,0] for u,i in series.values())
        for mode,(u,i) in series.items():
            count=np.searchsorted(u[0,:,0],cutoff,side='right')
            for cap in [1000,5000]:
                f=np.arange(10,cap+1,5)*1.e6
                s=spec(u[:,:count],i[:,:count],f,j)
                for key,ix in zones(j).items():
                    mat=db(s[ix]);r,k=np.unravel_index(mat.argmax(),mat.shape)
                    w.writerow([q,key,cap,mode,round(u[0,count-1,0]*1e9,4),ix[r]+1,int(f[k]/1e6),round(mat[r,k],4)])
