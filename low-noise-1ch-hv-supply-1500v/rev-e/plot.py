import csv
from pathlib import Path
root = Path(__file__).parent
def data(name):
    with (root / (name+'.csv')).open() as f:
        return list(csv.DictReader(f))
rows={r['case']:r for r in data('results')}
navy,green,red='#17334a','#00766b','#b64523'
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 490"><rect width="1240" height="490" fill="#f4f7f9"/>']
def text(x,y,label,size=16,color=navy,anchor='start'):
    s.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" font-weight="600" fill="{color}" text-anchor="{anchor}">{label}</text>')
def line(x,y,X,Y,color='#cbd6db',width=1):
    s.append(f'<path d="M{x} {y}L{X} {Y}" stroke="{color}" stroke-width="{width}"/>')
text(36,44,'HV 01   /   COLD START AND TRIP RESPONSE',25)
text(1200,44,'REV E2   •   ngspice 47',18,green,'end')
text(36,90,'Startup   /   V',20)
text(655,90,'Peak voltage after fault   /   V',20)
for v in range(0,1501,300):
    y=394-v*.17
    line(88,y,585,y)
    text(76,y+5,v,14,navy,'end')
for t in (0,45,90,135,180,230):
    x=88+t*497/230
    line(x,139,x,394)
    text(x,418,t,14,navy,'middle')
for n,c in [('endopen',red),('endcold',green)]:
    pts=' '.join(f"{88+float(r['ms'])*497/230:.2f},{394-float(r['V'])*.17:.2f}" for r in data(n+'-trace'))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="3"/>')
text(90,121,'1.5 MΩ load',15,green)
text(275,121,'No external load',15,red)
text(340,454,'Time   /   ms',15,navy,'middle')
for i,n in enumerate(['release0','release1','releaseD','fbopen0','fbopen','fbopenD']):
    v=float(rows[n]['maxhv'])
    y=151+i*35+(i//3)*61
    if i%3==0:
        text(655,y-25,['Load removed','Feedback open'][i//3],16)
    text(655,y+5,['No trip','Trip','Trip + 1 MΩ'][i%3],15)
    line(787,y,1096,y,'#dbe4ea',16)
    line(787,y,787+(v-1500)*2.8,y,red if i%3==0 else green,16)
    text(1115,y+5,f'{v:.2f}')
text(655,454,'Bars start at 1500 V. Idealized trip and discharge switch.',15)
(root/'results.svg').write_text('\n'.join(s+['</svg>']),encoding='utf8')
