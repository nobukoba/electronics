from pathlib import Path
import csv
d=Path(__file__).resolve().parents[1]/'timing/Y4'
def read(file,n):
    a=list(csv.DictReader((d/(file+'.csv')).open()))
    assert len(a)==n,(file,len(a))
    return a
for f,n in [('cb',27),('pulses',45),('sweep',225),('start',10),('passive',12),('candidate-start',9),('margin-start',9)]:
    read(f,n)
for name in ['candidate','alt']:
    a=read(name,103)
    assert [int(x['idx']) for x in a]==list(range(103))
    print(name)
    for k in ['peak_mV','width_ns','pos_mV','low_mV','tail']:
        b=[float(x[k]) for x in a]
        print(k,min(b),max(b))
    for k in ['hits','drives']:print(k,sum(float(x[k])!=1 for x in a))
    print('negative failures',sum(float(x['low_mV']) < -5 for x in a))
    print('tail failures',sum(float(x['tail']) > 2 for x in a))
