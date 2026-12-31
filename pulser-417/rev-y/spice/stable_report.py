"""Validate matched sweeps, summarize crossing and mesh differences."""
from pathlib import Path
import csv,numpy as np
out=Path(__file__).resolve().parents[1]/'timing/short5/stability'
def read(name,n=None):
    with (out/(name+'.csv')).open() as fp:
        rows=list(csv.DictReader(fp))
    assert n is None or len(rows)==n,(name,n,len(rows))
    return rows
def key(r):
    return r['case'].split('_mc')[-1],r['Z0'],r['term']
def indexed(rows):
    result={key(r):r for r in rows}
    assert len(result)==len(rows)
    return result
def group(rows,model):
    data=[r for r in rows if r['model']==model]
    return [r for r in data if 'mc' not in r['case']][0],indexed([r for r in data if 'mc' in r['case']])
def matrix(h,version,stop):
    tag=f'grid{h}_{stop}'
    if version=='Y1S':
        nominal,normal=group(read('paired'+str(h),111),tag)
        if stop==1020:
            extra=read('combined-seven',144) if h==20 else read('combined-'+tag,72)
            mismatch=indexed([r for r in extra if r['Z0']!='50'])
        else:mismatch={}
    else:
        raw=read('alt-'+('seven' if h==20 and stop==1020 else tag),109)
        nominal=raw[0]
        normal=indexed([r for r in raw[1:] if r['Z0']=='50'])
        mismatch=indexed([r for r in raw[1:] if r['Z0']!='50'])
    assert len(normal)==36
    if stop==1020:assert len(mismatch)==72
    return nominal,normal,mismatch
def report(grids):
    metrics='peak_mV width_ns positive_mV delay_ns low_after_reset_mV'.split()
    with (out/'summary.csv').open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['variant','grid_mm','window_ps','load','n',*['nom_'+k for k in metrics],
            *['max_abs_delta_'+k for k in metrics],'min_delay_ns','max_delay_ns','worst_low_mV','max_positive_mV',
            *['cases_extra'+str(h) for h in [5,6,7,8,9,10,11,12,15]]])
        for version in ('Y1S','Y1G'):
            _,ref,stress=matrix(20,version,1020)
            for h in grids:
                for stop in (1020,890,760):
                    nominal,base,other=matrix(h,version,stop)
                    for kind,data,original in [('line50',base,ref),('mismatch',other,stress)]:
                        if not data:continue
                        assert data.keys()==original.keys()
                        diff=[max(abs(float(data[i][k])-float(original[i][k])) for i in data) for k in metrics]
                        rows=list(data.values())
                        def values(k):return [float(r[k]) for r in rows]
                        assert np.isfinite(diff).all()
                        w.writerow([version,h/100,stop,kind,len(rows),*[nominal[k] for k in metrics],
                                    *np.round(diff,8),min(values('delay_ns')),max(values('delay_ns')),
                                    min(values('low_after_reset_mV')),max(values('positive_mV')),
                                    *[sum(x>0 for x in values('extra'+str(a))) for a in [5,6,7,8,9,10,11,12,15]]])
    for name in ['reference','paired20']:
        assert len(read(name,111))==111
    rows=read('reference')
    old=read('../corrected',108)
    original={(r['model'],r['tag']):r for r in old}
    for r in rows:
        if 'mc' in r['case']:
            baseline=original[r['model'],r['case']]
            assert abs(float(baseline['peak'])-float(r['peak_mV']))<.001
            assert int(baseline['extra'])==float(r['extra10'])
    print('PASS paired reference and counts',grids)
if __name__=='__main__':
    import sys
    report([20] if '--coarse' in sys.argv else [20,16])
