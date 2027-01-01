"""SG32 PCB route generator. Coordinates relative to PCB top left in mm."""
import pcbnew as k, json, math
from pathlib import Path
def route(b,fps,nets,pt):
    escape=json.loads(Path('design/escape.json').read_text())
    def draw(layer,net,points,width):
        for a,z in zip(points,points[1:]):
            if a==z:continue
            t=k.PCB_TRACK(b);t.SetLayer(layer);t.SetNet(net);t.SetWidth(k.FromMM(width));t.SetStart(a);t.SetEnd(z);b.Add(t)
    def via(net,pos):
        v=k.PCB_VIA(b);v.SetViaType(k.VIATYPE_THROUGH);v.SetLayerPair(k.F_Cu,k.B_Cu)
        v.SetPosition(pos);v.SetWidth(k.FromMM(.4));v.SetDrill(k.FromMM(.2));v.SetNet(net);b.Add(v)
    routes={}
    for name,path in escape.items():
        n=nets[name];ch=int(name[2:4]);p=name[-1]=='P'
        s=1 if ch<16 else -1
        i=ch if s==1 else 31-ch
        layer=[k.B_Cu,k.In3_Cu][i%2]
        def local(x,y):return pt(round(45+s*x,6),round(y,6))
        ball=next(t for t in fps['U1'].Pads() if t.GetNetname()=='/'+name)
        j=next(t for t in fps['J1'].Pads() if t.GetNetname()=='/'+name)
        x=s*(k.ToMM(j.GetPosition().x)-145);y=k.ToMM(j.GetPosition().y)-60-(0 if p else 3.81)
        fan=[local(a/10,b/10) for a,b in path]
        assert abs(k.ToMM((fan[0]-ball.GetPosition()).EuclideanNorm())-.7071)<.001
        # Shift the via along the D2 dogbone to give ground C2 an exit.
        # Account for both dogbones when tuning the pair.
        if name=="CH26_N":fan[:1]=[pt(39.125,29.125),pt(38.875,29.125)]
        draw(k.F_Cu,n,[ball.GetPosition(),fan[0]],.12);via(n,fan[0])
        draw(layer,n,fan,.1)
        d=-.16 if p else .16
        r=15-i;X=10+1.05*r;Y=25.5+i;B=46+.26*r
        u=(math.sqrt(2)-1)*d
        points=[(9,Y-d),(X-.65+u,Y-d),(X+d,Y+.65-u),(X+d,B+u),(x+d,B+X-x+u)]
        if p:points.extend([(x+d,y-.55),(x,y-.39)])
        else:points.extend([(x+d,y-1.38),(x+1.03,y-.51),(x+1.03,y+.44),(x+.13,y+1.34),(x+.13,y+2.8),(x,y+2.93)])
        main=[fan[-1]]+[local(*v) for v in points]+[j.GetPosition()]
        length=sum(math.hypot(b.x-a.x,b.y-a.y) for path in [fan,main] for a,b in zip(path,path[1:]))/1e6
        routes[name]=(layer,n,main,length+math.hypot(fan[0].x-ball.GetPosition().x,fan[0].y-ball.GetPosition().y)/1e6,s)
    for name,(layer,n,main,length,s) in routes.items():
        if name.endswith('_P'):
            delta=routes[name[:-1]+'N'][3]-length
            count=3
            bevel=.22
            amp=delta/(2*count)+2*bevel*(2-math.sqrt(2))
            assert .7<amp<1.3
            x=k.ToMM(main[3].x)-100
            y=k.ToMM(main[3].y)-60+.33
            pitch=1.32
            extra=[]
            for j in range(count):
                v=y+j*pitch
                c=bevel
                h=pitch/2
                for dx,dy in [(0,0),(c,c),(amp-c,c),(amp,2*c),(amp,h),(amp-c,h+c),(c,h+c),(0,h+2*c)]:
                    extra.append(pt(x-s*dx,v+dy))
            main[4:4]=extra
        draw(layer,n,main,.135 if layer==k.B_Cu else .105)
    assert len(escape)==64
    # Local ground returns at the nearest free 1 mm interstices.
    def xy(a):return k.ToMM(a.x)-100,k.ToMM(a.y)-60
    def dist(x,y,a,b):
        dx=b[0]-a[0];dy=b[1]-a[1]
        t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
        return math.hypot(a[0]+t*dx-x,a[1]+t*dy-y)
    taken={xy(t.GetPosition()) for t in b.GetTracks() if isinstance(t,k.PCB_VIA)}
    segs=[(xy(t.GetStart()),xy(t.GetEnd()),.401+k.ToMM(t.GetWidth())/2) for t in b.GetTracks() if not isinstance(t,k.PCB_VIA)]
    count=0
    for pad in sorted(fps['U1'].Pads(),key=lambda t:t.GetNumber()):
        if pad.GetNetname()!='/GND':continue
        x,y=xy(pad.GetPosition())
        if abs(x-45)<1.5:continue
        choices=[(x+dx,y+dy) for dx in [-.5,.5] for dy in [-.5,.5]]
        choices.sort(key=lambda q:min(math.dist(q,v) for v in taken))
        for pos in choices:
            if min(math.dist(pos,v) for v in taken)<.8:continue
            if any(dist(*pos,a,z)<d for a,z,d in segs):continue
            taken.add(pos);via(nets['GND'],pt(*pos));draw(k.F_Cu,nets['GND'],[pad.GetPosition(),pt(*pos)],.16)
            count+=1;break
    print('GND returns',count)


