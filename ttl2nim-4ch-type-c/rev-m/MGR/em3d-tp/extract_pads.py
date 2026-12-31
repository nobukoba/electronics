"""Read all nine probe pads and stubs from the current KiCad board."""
import pcbnew as k,sys,csv
b=k.LoadBoard(sys.argv[1])
def pos(p):return [round(p.x/1e6-90,6),round(p.y/1e6-50,6)]
with open('pads.csv','w',newline='') as fp:
 w=csv.writer(fp,lineterminator='\n')
 w.writerow('ref net x y via_x via_y diameter width'.split())
 for n in range(1,10):
    ref=f'TP{n}';p=b.FindFootprintByReference(ref).FindPadByNumber('1')
    a=p.GetPosition()
    t,=[t for t in b.GetTracks() if t.GetStart()==a and t.GetLayer()==0 and t.GetNetCode()==p.GetNetCode()]
    w.writerow([ref,p.GetNetname(),*pos(a),*pos(t.GetEnd()),round(p.GetSizeX()/1e6,5),round(t.GetWidth()/1e6,5)])
