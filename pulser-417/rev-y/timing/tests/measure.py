"""Evaluate one unaveraged negative pulse per CSV. Only NumPy is required."""
import argparse,csv,sys
from pathlib import Path
from thresholds import np,levels,events,edge

def analyse(path,skip=1,unit='sV',cols=(0,1)):
    a=np.loadtxt(path,delimiter=',',usecols=cols,skiprows=skip,ndmin=2)
    if len(a)<50 or not np.isfinite(a).all():raise ValueError('Need finite samples')
    t,y=a.T.copy()
    if unit=='sV':t*=1e9;y*=1000
    if np.any(np.diff(t)<=0):raise ValueError('Time must increase within a single capture')
    j=y.argmin();t-=t[j]
    pre=t<-4
    if pre.sum()<10 or t[-1]<50:raise ValueError('Need >=10 baseline samples before -4 ns and >=50 ns after peak')
    baseline=np.median(y[pre]);y-=baseline
    pk=y[j]
    if pk>=0:raise ValueError('No negative pulse')
    def width(r):
        a=np.where(y[:j]>pk*r)[0]
        b=np.where(y[j:]>pk*r)[0]
        if not len(a) or not len(b):raise ValueError('Incomplete pulse')
        return edge(t,y,a[-1],pk*r),edge(t,y,j+b[0]-1,pk*r)
    l,h=width(.5)
    q=(t>=15)&(t<50)
    for hyst in (0,2):
        for m in levels:
            if y[0]<=-m:raise ValueError('Capture starts below threshold. Check baseline or noise')
            hits=events(t,y,m,hyst)
            # Identify the excursion containing the peak, counting earlier noise separately.
            main=next((i for i,(x,w,_) in enumerate(hits) if x<=0<=x+w),None)
            if main is None:continue
            start=hits[main][0]
            rest=hits[main+1:]
            yield [Path(path).name,round(t[-1],4),round(np.median(np.diff(t)),6),round(baseline,5),round(y[pre].std(),5),round(pk,5),round(h-l,5),round(y[q].min(),5),round(y[q].max(),5),hyst,-m,main,len(rest),*(np.round([rest[0][0]-start,rest[0][1],rest[0][2]],5) if rest else ('','',''))]
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('csv',nargs='+')
    ap.add_argument('--skip',type=int,default=1)
    ap.add_argument('--cols',type=int,nargs=2,default=(0,1))
    ap.add_argument('--units',choices=['sV','nsmV'],default='sV')
    args=ap.parse_args()
    data=[r for path in args.csv for r in analyse(path,args.skip,args.units,args.cols)]
    if not data:raise SystemExit('No main pulse crossed any configured threshold')
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('file end_ns dt_ns baseline_mV baseline_sd_mV peak_mV width_ns min15_50_mV max15_50_mV hysteresis_mV threshold_mV before_main extra first_delay_ns first_width_ns first_min_mV'.split())
    w.writerows(data)
