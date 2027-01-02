import csv,sys,math

def export():
    import pcbnew as p
    board=p.LoadBoard("sg32.kicad_pcb")
    pts={}
    for f in board.GetFootprints():
        for a in f.Pads():
            if not a.GetNumber(): continue
            ref=f.GetReference()
            name=ref if ref.startswith('TP') else ref+'.'+a.GetNumber()
            x,y=p.ToMM(a.GetPosition())
            pts[name]=(a.GetNetname(),round(x-100,6),round(y-60,6),*p.ToMM(a.GetSize()),board.GetLayerName(f.GetLayer()))
    with open('endpoints.csv') as inp:
        rows=list(csv.DictReader(inp))
    assert len({r['net'] for r in rows})==64
    for r in rows:
        for k in ('source','connector'):
            net,x,y=pts[r[k]][:3]
            assert net==r['net'] and max(abs(x-float(r[k+'_x'])),abs(y-float(r[k+'_y'])))<=.050001,(r,k,x,y)
    with open('probes.csv','w',newline='') as out:
        w=csv.writer(out)
        w.writerow(['revision','point','net','x_mm','y_mm','w_mm','h_mm','side','reference'])
        for key in sorted(pts):
            if key.startswith(('TP','J1.')):
                net=pts[key][0]
                ref='GND' if net=='/GND' else 'TP2'
                if net.startswith('/CH'):
                    ref=next(r['connector'] for r in rows if r['net']==net[:-1]+('N' if net.endswith('P') else 'P'))
                w.writerow(['ROUTE8',key,*pts[key],ref])

def diagnose(row):
    if row.get('revision')!='ROUTE8': return 'revision'
    try:
        low=float(row['low_ns'])
        crossings=[int(row[k]) for k in ('minus100','zero','plus100')]
        if not math.isfinite(low) or low<0 or row['channel'] not in {f'CH{i:02}' for i in range(32)}: return 'missing'
    except (KeyError,ValueError,TypeError): return 'missing'
    if crossings!=[4]*3: return 'edges'
    return 'short' if low<1 else 'candidate'

if __name__=='__main__':
    if sys.argv[1:]==['--export']: export()
    else:
        with open(sys.argv[1] if len(sys.argv)>1 else 'sample.csv',encoding='utf-8-sig') as src:
            for row in csv.DictReader(src):
                result=diagnose(row)
                print(row.get('channel'),result)
                if len(sys.argv)==1: assert result==row['expected']
