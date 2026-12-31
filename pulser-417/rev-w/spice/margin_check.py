from damping import *
if __name__=='__main__':
    rows=[]
    for k in ('W0','W5','A0','A5'):
        r=next(r for r in csv.reader((base/'robust.csv').read_text().splitlines()) if r[0]==k)
        rows.append((k,*map(float,r[1:10]),2))
    sweep('margin_check.csv',rows)
