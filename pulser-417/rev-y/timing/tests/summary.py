"""Check records, plot traces and summarize additional negative crossings."""
from thresholds import np,levels
import csv,itertools
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent
def read(name):
    with (root/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def key(row):
    return tuple(row[k] for k in 'case length_m input_pF term_ohm line_ohm step_ps'.split())
def validate(name,n):
    data=read(name);events=read(name+'-events')
    assert len(data)==len(set(map(key,data)))==n
    assert all(float(r['peak_mV'])<0 and float(r['width_ns'])>0 for r in data)
    expected=0
    for r in data:
        for h,k in itertools.product((0,2),levels):
            ev=[e for e in events if key(e)==key(r) and int(e['threshold_abs_mV'])==k and int(e['hysteresis_mV'])==h]
            assert len(ev)==int(r[f'extra_{k}mV_h{h}'])
            expected+=len(ev)
    assert expected==len(events)
    assert all(float(e['below_ns'])>0 and float(e['delay_from_trigger_ns'])>0 for e in events)
    return data,events
def stats():
    with (root/'summary.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('set total threshold_mV hyst_mV any_extra width_ge_1ns width_ge_2ns after_20ns after_40ns latest_ns'.split())
        for name,n in [('grid',105),('stress',59),('focus',27),('mesh',13),('short',36),('limit',6)]:
            data,events=validate(name,n)
            for label,subset in [('all',data)]+([('nominal_R',[r for r in data if r['term_ohm']=='50'])] if name=='grid' else [('mc',[r for r in data if r['case'].startswith('mc')])] if name=='stress' else []):
                keys=set(map(key,subset))
                for h,k in itertools.product((0,2),levels):
                    ev=[e for e in events if key(e) in keys and int(e['threshold_abs_mV'])==k and int(e['hysteresis_mV'])==h]
                    def count(field,x):return len({key(e) for e in ev if float(e[field])>=x})
                    w.writerow([name+'_'+label,len(subset),-k,h,len(set(map(key,ev))),count('below_ns',1),count('below_ns',2),count('delay_from_trigger_ns',20),count('delay_from_trigger_ns',40),max((float(e['delay_from_trigger_ns']) for e in ev),default='')])
    assert len(read('battery'))==16

def plot():
    data,_=validate('grid',105)
    img=Image.new('RGB',(2840,1830),'#f8fafb')
    d=ImageDraw.Draw(img)
    ink='#123348';teal='#00766e';red='#be4e2e';purple='#6857a0'
    def txt(x,y,t,n=17,color=ink,b=False,anchor='lm'):
        d.text((2*x,2*y),str(t),fill=color,font=ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf',n*2),anchor=anchor)
    def line(points,c,width=1):
        d.line([(2*x,2*y) for x,y in points],fill=c,width=width*2)
    txt(46,44,'PP417   /   Y1K     +     Receiver sensitivity',32,b=True)
    txt(1370,44,'50 ohm coax     /     ngspice simulation',21,anchor='rm')
    txt(46,99,'Additional crossings at -10 mV     /     0 mV hysteresis',22,b=True)
    txt(1370,99,'Columns: input capacitance (pF)     /     Rows: cable length (m)',17,anchor='rm')
    for j,r in enumerate([48,50,52]):
        x=94+453*j
        txt(x+181,153,f'{r} ohm termination',20,ink,True,'mm')
        for col,cap in enumerate([0,.5,1,2,3,5,10]):
            u=x+52*col
            txt(u+24,191,cap,17,anchor='mm')
            for row,l in enumerate([.5,1,1.5,2,3]):
                v=211+41*row
                if not col:txt(x-14,v+18,l,17,anchor='rm')
                match=[a for a in data if float(a['length_m'])==l and int(a['term_ohm'])==r and float(a['input_pF'])==cap]
                assert len(match)==1
                z=int(match[0]['extra_10mV_h0'])
                d.rounded_rectangle((2*u,2*v,2*(u+48),2*(v+37)),radius=8,fill=['#dceeea','#ffd9ba','#bd462d'][min(z,2)])
                txt(u+24,v+18,z,18,'white' if z>=2 else red if z else teal,True,'mm')
    txt(46,461,'Reflections after the main pulse    /    50 ohm termination',22,b=True)
    for j,lines in enumerate([[(1,0),(1,2),(1,5)],[(.5,2),(1,2),(2,2)]]):
        x=103+685*j
        lo,hi=(-35,30)
        X=lambda t:x+555*(t-7)/27
        Y=lambda v:818-(v-lo)*261/(hi-lo)
        for v in [-30,-20,-10,0,10,20,30]:
            line([(x,Y(v)),(x+555,Y(v))],'#97adba' if v==0 else '#dbe5e9')
            txt(x-11,Y(v),v,16,anchor='rm')
        for v in [8,12,16,20,24,28,32]:
            line([(X(v),557),(X(v),818)],'#dbe5e9')
            txt(X(v),842,v,16,anchor='mm')
        for v in range(x,x+550,15):line([(v,Y(-10)),(v+8,Y(-10))],ink)
        txt(x-57,532,'mV',15)
        for i,((l,c),color) in enumerate(zip(lines,[teal,red,purple])):
            txt(x+i*188,511,f'{l} m   /   {c} pF',17,color,True)
            t,y=np.loadtxt(root/f'wave-{l}m-{c}p.csv',delimiter=',',skiprows=1).T
            indices=np.flatnonzero((t>=7)&(t<=34)&(y>=lo)&(y<=hi))
            for a in np.split(indices,np.flatnonzero(np.diff(indices)>1)+1):
                if len(a)>1:line(zip(X(t[a]),Y(y[a])),color,2)
        txt(x+280,883,'Time from negative peak (ns)',17,anchor='mm')
    img.resize((1420,915),Image.Resampling.LANCZOS).save(root/'receiver.png')
if __name__=='__main__':
    plot()
    stats()
