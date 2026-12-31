import csv,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
names=['rated','fine','open','light','half','meter1M','coupled','smaller']
def read(f):return list(csv.DictReader(Path(f).read_text().splitlines()))
d={n:read('D2-'+n+'.csv')[0] for n in names}
with open('summary.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(d['rated']),lineterminator='\n')
    w.writeheader();w.writerows(d.values())
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 505"><rect width="1160" height="505" fill="#f4f8fa"/>']
ink='#153049';green='#00796e';orange='#bb4625'
def text(x,y,t,size=16,color=ink,align='start'):
    s.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-weight="600" font-size="{size}" fill="{color}" text-anchor="{align}">{t}</text>')
def line(x,y,X,Y,c='#c4d1d6',w=1):
    s.append(f'<path d="M{x} {y}L{X} {Y}" stroke="{c}" stroke-width="{w}"/>')
text(35,43,'HV 01     /     STARTUP + OUTPUT VARIATION',24)
text(1125,41,'ngspice 47     •     D2',17,green,'end')
text(35,90,'External load open   /   V',19)
text(590,90,'78–80 ms    /    mV peak-to-peak',19)
for v in range(1400,1601,50):
    y=405-(v-1400)*1.25
    text(82,y+5,v,14,ink,'end');line(94,y,526,y)
for ms in (20,30,40,50,60,70,80):
    x=94+(ms-20)*7.2
    text(x,430,ms,14,ink,'middle');line(x,155,x,405)
text(310,457,'Time   /   ms',15,ink,'middle')
for fn,c in [('trial/open-trace.csv',orange),('D2-open-trace.csv',green)]:
    pts=[]
    for r in read(fn):
        t=float(r['time_ms']);v=float(r['hv_V'])
        if t>=20-1e-6:pts.append(f'{94+(t-20)*7.2:.2f},{405-(v-1400)*1.25:.2f}')
    s.append('<polyline fill="none" stroke="'+c+'" stroke-width="3" points="'+' '.join(pts)+'"/>')
text(93,131,'D1   1571.66 V max',16,orange);text(310,131,'D2   1502.97 V max',16,green)
for i,(name,title) in enumerate([('rated','1 mA'),('fine','1 mA / fine'),('light','150 µA'),('smaller','3.3 nF'),('coupled','Cx = 0.1 pF'),('open','No load')]):
    val=float(d[name]['hv2ms_mVpp']);y=155+i*48
    text(590,y+5,title);line(730,y,1050,y,'#e1e8ed',17)
    col=green if val<=5 else orange
    line(730,y,730+val*15,y,col,17);text(1062,y+6,f'{val:.2f}',16,col)
line(805,121,805,418,ink,2);text(813,123,'5 mV target',14)
text(590,456,'Includes settling drift. Unfiltered time windows.',15)
text(590,480,'No random noise in transient simulation.',15)
Path('results.svg').write_text('\n'.join(s+['</svg>']),encoding='utf8')
