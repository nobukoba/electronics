"""SG32 filter study. Replace only tracks in the generated pre-review board."""
import pcbnew as k

def xy(p):return (round(p.x/1e6-100,6),round(p.y/1e6-60,6))
def pos(p):return k.VECTOR2I(round(p[0]*1e6)+100000000,round(p[1]*1e6)+60000000)
def route(b):
    old=list(b.GetTracks())
    def path(n,l,w,*points):
        for a,c in zip(points,points[1:]):
            t=k.PCB_TRACK(b);t.SetNet(b.FindNet('/'+n));t.SetLayer(b.GetLayerID(l+'.Cu'))
            t.SetStart(pos(a));t.SetEnd(pos(c));t.SetWidth(round(w*1e6))
            assert legal(a,c),(n,a,c)
            b.Add(t)
    def legal(a,c):
        x,y=abs(pos(a).x-pos(c).x),abs(pos(a).y-pos(c).y)
        return (x or y) and (not x or not y or x==y)
    def bend(n,l,w,a,c,first):
        x,y=c[0]-a[0],c[1]-a[1]
        d=min(abs(x),abs(y))
        u,v=d if x>0 else -d,d if y>0 else -d
        mid=(a[0]+u,a[1]+v) if first else (c[0]-u,c[1]-v)
        path(n,l,w,a,mid,c)
    for t in old:
        if isinstance(t,k.PCB_VIA):continue
        a,c=xy(t.GetStart()),xy(t.GetEnd())
        n,l,w=t.GetNetname()[1:],b.GetLayerName(t.GetLayer())[:-3],t.GetWidth()/1e6
        if (l!='F' and ((w==.2 and n in ('1V0','1V8','2V5')) or
            (n=='RAW5' and w==.18) or (n=='EXT5') or (n=='1V0' and w in (.85,1.25)) or
            (n=='START') or (n=='1V8' and w==1))) or (l=='F' and n in ('SOFT5','SW2','DAMP')):
            b.Remove(t);continue
        if n=='RAW5' and l=='F' and w==.65:
            b.Remove(t);continue
        if n=='1V8' and l=='F' and a==(58.225,35.55):
            b.Remove(t);path(n,l,w,(a[0],c[1]),c);continue
        if n in ('FB1','FB2','FB3'):
            b.Remove(t);continue
        if legal(a,c):continue
        b.Remove(t)
        if l=='F' and (n=='CT' or (n=='EXT5' and w==.55) or (n=='1V8' and w==.8)):
            path(n,l,w,(a[0],c[1]),c) if n!='CT' else path(n,l,w,a,(c[0],a[1]))
        elif n=='1V0' and l=='In3' and a==(41.41254,22.44009):
            # Join both C60 power vias on the side feeding C59.
            bend(n,'B',w,a,c,True)
        elif n=='1V0' and l=='In3' and a==(43.575,22):path(n,l,w,a,(48,22),(48.4,22.4),c)
        elif n=='1V8' and l=='In3':path(n,l,w,a,(57,32.82245),c)
        elif n=='START':path(n,l,w,a,(a[0],c[1]))
        elif n=='RAW5' and w==.18:bend(n,l,w,a,c,True)
        elif n=='1V0' and w==.8:path(n,l,w,(a[0],c[1]),c)
        else:bend(n,l,w,a,c,n=='SW1' or (n=='EXT5' and w==.45) or (l=='In3' and a[0] in (41.41254,51.425)))
    # Sense each rail at the output capacitor via, not along the load trunk.
    path('1V0','In3',.2,(17.575,13.45),(14.8,16.225),(14.8,18.87),(12.72,20.95))
    path('1V8','In3',.2,(17.413,24),(14.85,26.563),(14.85,28.91),(12.2,31.56))
    path('2V5','In3',.2,(20.0187,32.4),(12.65,32.4),(7.65,37.4),(7.65,38.85))
    path('1V0','In3',1.25,(12.72,20.95),(17.85,20.95),(19,19.8),(41.375,19.8),(43.575,22))
    path('1V0','B',.85,(43.575,22),(47,22),(51.425,26.425),(51.425,35.45))
    path('1V8','In3',1,(12.2,31.56),(17,31.56),(17.3,31.26),(22,31.26),(28.3,37.56),(57.71755,37.56),(59.28746,35.99009))
    path('EXT5','B',.85,(4.60541,18.96459),(5.61,17.96),(13.945,17.96),(13.945,28.15),(14.795,29),(16.645,29),(16.645,37.4))
    path('RAW5','F',.65,(5.0775,10.89),(12.5,10.89))
    path('RAW5','B',.18,(1.6,11.17),(3.0,11.17),(3.53317,11.70317),(5.89067,11.70317))
    path('START','In3',.2,(6.2275,8.99),(5.0422,8.99),(2.03,12.0022))
    path('SW2','F',.52,(9.8625,27.1475),(7.3737,29.6363),(7.3737,30.3116))
    path('DAMP','F',.55,(3.43,18.1864),(1.5722,18.1864),(1.5722,20.03))
    path('SOFT5','F',.55,(2.8025,10.89),(2.8025,11.95),(4.8,11.95),(6.3,13.45))
    path('SOFT5','F',.6,(6.3,13.45),(8.575,13.45))
    path('FB1','F',.18,(11.7699,15.0551),(13.375,13.45),(14.925,13.45))
    path('FB2','F',.17,(12.1375,25.2475),(11.0617,24.1717),(11.0617,23.7))
    path('FB2','F',.17,(11.0617,23.7),(14.863,23.7))
    path('FB3','F',.17,(14.8613,34.5035),(14.8613,33.4214),(15.8827,32.4),(17.4687,32.4))
