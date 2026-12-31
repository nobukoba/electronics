from pathlib import Path
out=Path(__file__).parent
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1540 910"><rect width="1540" height="910" fill="#f7fafb"/>']
ink='#17324a';teal='#00786e';red='#b54623'
def label(x,y,t,size=17,col=ink,pos='middle'):
    s.append(f'<text x="{x}" y="{y}" text-anchor="{pos}" font-family="Arial,sans-serif" font-size="{size}" font-weight="600" fill="{col}">{t}</text>')
def line(d,col=ink):
    s.append(f'<path d="{d}" stroke="{col}" stroke-width="2.4" fill="none"/>')
def box(x,y,w,h,c='#e6eff4'):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{c}"/>')
def dot(x,y):s.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{ink}"/>')
def gnd(x,y):line(f'M{x} {y}v10m-15 0h30m-25 6h20m-15 6h10')
def cap(x,y,w,t):
    h=w/2-5
    line(f'M{x} {y}h{h}m0 -16v32m10 0v-32m0 16h{h}')
    label(x+w/2,y-26,t,16,teal)
def shunt(x,y,h,t,res=False):
    line(f'M{x} {y}v{h/2-20}'+('m-8 0h16v40h-16v-40m8 40' if res else 'v15m-15 0h30m0 10h-30m15 0v15')+f'v{h/2-20}')
    dot(x,y);gnd(x,y+h);label(x+19,y+h/2+5,t,15,teal,'start')
def resistor(x,y,w,t):
    h=w/2-24
    line(f'M{x} {y}h{h}m0 -8h48v16h-48v-16m48 8h{h}')
    label(x+w/2,y-21,t,15,teal)
box(0,0,1540,85,ink);label(42,52,'HV 01    /    +1.5 kV     •     1 mA     /     SECONDARY &amp; CONTROL',27,'white','start')
label(1490,51,'REV D2    |    SIMULATION ONLY',18,'#ffd98a','end')
label(42,125,'01    POSITIVE HALF-WAVE MULTIPLIER     /     100 kHz',18,teal,'start')
label(1030,125,'02    FILTER + OUTPUT',18,teal,'start')
# acin drives C1 and C3, C5 form pump string
x0=160; y=300
line('M40 195H160');label(80,181,'ACIN')
for i in range(3):
    x=x0+280*i
    cap(x-140 if i else 160,195,280 if i else 140,['C1  47n','C3  47n','C5  47n'][i])
    line(f'M{x+140} 195V300')
    cap(x,420,280,'C%d  47n'%(2*i+2))
    line(f'M{x} 300V420')
line('M1000 300V420');gnd(160,420)
for i in range(6):
    x=x0+140*i
    line(f'M{x} 300h56m0 -14v28l28 -14l-28 -14m28 0v28m0 -14h56')
    label(x+70,275,'D'+str(i+1),16)
    dot(x+140,300)
    label(x+140,326 if i%2==0 else 276,['A','B','C','D','E','RAW'][i],15,red)
line('M1000 300h35');resistor(1035,300,145,'R7  10k');resistor(1180,300,145,'R8  10k')
shunt(1180,300,120,'C7  6.8n');shunt(1325,300,120,'C8  6.8n')
line('M1325 300H1495');label(1440,285,'HV OUT',19,red)
line('M1325 300V195H1270');cap(1080,195,190,'Cx  swept');label(1055,201,'ACIN',15);label(1180,282,'MID',14)
box(35,493,1470,258)
label(55,526,'03    TERMINAL SENSE    /    MONITOR',18,teal,'start')
label(78,601,'HV',18,red);line('M100 595H270')
shunt(135,595,85,'150M',True);shunt(240,595,85,'LOAD',True)
resistor(270,595,240,'Rhi  10 × 9.99M')
line('M510 595H790');label(602,582,'FB',17,red)
shunt(510,595,85,'100k',True);shunt(665,595,85,'1n')
line('M790 555V635L870 595Z');label(815,601,'1×')
resistor(870,595,170,'Rmon  100Ω');line('M1040 595H1180');shunt(1040,595,85,'10M',True)
label(1208,601,'MON',18,red)
label(1270,583,'+1.500 V FS',19,ink,'start');label(1270,610,'1 / 1000',17,teal,'start')
label(805,724,'Cable 100 pF across LOAD   •   Ideal unity buffer   •   One common return in this model',16)
label(43,791,'04    BEHAVIORAL DRIVE',18,teal,'start')
for x,w,t in [(40,265,'1.5 V   /   10k pot'),(340,235,'20 ms soft start'),(610,295,'PI + feedforward  ← FB'),(940,262,'Sine   /   0–285 Vpk'),(1237,268,'150Ω  +  100µH  → ACIN')]:
    box(x,811,w,53,'#d7eeea');label(x+w/2,844,t,17)
    if x<1200:label(x+w+17,844,'→',22)
label(1490,892,'ACIN shunt 20 pF    /    See hv.cir for models    /    NOT FOR CONSTRUCTION',15,red,'end')
(out/'circuit.svg').write_text('\n'.join(s+['</svg>']),encoding='utf8')
