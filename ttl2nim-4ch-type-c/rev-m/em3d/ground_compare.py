from pathlib import Path
import sys
exec(Path('measure.py').read_text(encoding='utf-8-sig').split('if __name__')[0])
f=np.arange(1,501)*1e7
with open('comparison.csv','w',newline='') as fp:
 w=csv.writer(fp)
 w.writerow('source version ns band_GHz adjacent_peak_dB peak_GHz adjacent_rms_dB through_min_dB pulse_peak_uV'.split())
 for src in (5,12):
  a=traces(Path(sys.argv[1])/('full'+str(src)))
  b=traces('full'+str(src))
  n=min(a[0].shape[1],b[0].shape[1])
  j=src-1
  for ver,(u,i) in zip(('M','G'),(a,b)):
   S=spec(u[:,:n],i[:,:n],f,j)
   for band in (1,3,5):
    v=S[zones(j)['adjacent'],:band*100]
    row=[src,ver,round(u[0,n-1,0]*1e9,4),band,round(db(v).max(),2),round(f[np.argmax(abs(v))%v.shape[1]]/1e9,2),round(db(np.sqrt(np.mean(abs(v)**2))),2),round(db(S[j^1,:band*100]).min(),2)]
    amp=1.65 if src==5 else -.8
    freq=f[:band*100]
    pulse=amp*.2*np.sinc(freq*20e-9)*np.exp(-.5*(2*np.pi*freq*1e-9/2.5631)**2-2j*np.pi*freq*35e-9)
    wave=np.fft.irfft(np.c_[np.zeros(len(v)),v*pulse],n=10000,axis=1)*1e10
    row.append(round(abs(wave).max(),3))
    print(row);w.writerow(row)
