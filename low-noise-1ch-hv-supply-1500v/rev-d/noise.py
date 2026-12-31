from pathlib import Path
from engine import run,vector
import csv
p=Path(__file__).resolve().parent
net=(p/'noise.cir').read_text()
with (p/'thermal.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['Req_kohm','Ceq_nF','feedback_resistors_noisy','HV_uVrms'])
    for r in (30,50,70):
        for c in (8,15,30):
            for on in (True,False):
                deck=net.replace('50k noisy',str(r)+'k noisy').replace('15n',str(c)+'n')
                if not on:deck=deck.replace('99.9meg','99.9meg noisy=0').replace('100k','100k noisy=0')
                run(deck)
                w.writerow([r,c,int(on),round(1e6*vector('onoise_total')[0],4)])
