from conductors import graph
import csv
with open('pad-check.csv','w',newline='') as file:
 w=csv.writer(file,lineterminator='\n')
 w.writerow('grid ref net pad root return gnd connected'.split())
 for mode in ('full','fine'):
    nodes=graph('pec'+mode+'/PEC_dump.vtp')
    ref=nodes[9,9.46,-.21]
    occupied={nodes[x,y,0] for x in [9,34.75] for y in [12,22,32,42]}
    for r in csv.DictReader(open('pec'+mode+'/snapped.csv')):
        px,py,ax,ay=(round(float(r[k]),5) for k in ['px','py','ax','ay'])
        a,b,c=[nodes.get(x) for x in [(px,py,0),(ax,ay,0),(ax,ay,-.21)]]
        ok=a==b and a is not None and c==ref and ((a==ref) == (r['net']=='GND')) and a not in occupied
        w.writerow([mode,r['ref'],r['net'],a,b,c,ref,ok])
        if r['net']!='GND':occupied.add(a)
        assert ok,(mode,r,a,b,c,ref)
