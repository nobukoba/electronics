import os,csv,bisect
from pathlib import Path
from engine import run,vector
os.chdir(Path(__file__).resolve().parent)
with open('pd.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['VBUS','contract','bulk_uF','peak_A','bus_max_V','early_EN','armed_EN','lost_EN','restore_EN','rearm_EN'])
    for v,c,u in [(5,0,220),(15,0,220),(12,1,220),(15,1,220),(15,1,470),(20,1,220)]:
        run(Path('pd.cir').read_text().replace('level=15 contract=1 cap=220u',f'level={v} contract={c} cap={u}u'))
        t,b,i,e=map(vector,['time','bus','i(vport)','en'])
        assert t[-1]>=0.064999
        flags=[int(e[bisect.bisect_left(t,a/1000)]) for a in (1,25,31,59,64)]
        assert flags==([0,1,0,0,1] if v==15 and c else [0]*5)
        w.writerow([v,c,u,round(-min(i),5),round(max(b),4),*flags])
