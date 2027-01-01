from bridge import *
traces=json.loads(Path('design/bridge.json').read_text())
for n,start,end in [('PWREN_B',[49.7,18.],[35.2,44.]),('BUF_OE_B',[23.9,37.4],[36.8,44.])]:
    i=next(i for i,t in enumerate(traces) if t[0]==n and t[1:3]==start)
    j=next(j for j,t in enumerate(traces) if j>=i and t[0]==n and t[3:5]==end)
    assert all(r[0]==n for r in traces[i:j+1])
    del traces[i:j+1]
objs['tracks']+=traces
Path('design/base.json').write_text(json.dumps(traces))
todo.clear()
connect('U1','G11','R6',2)
for i,ball in enumerate(['L7','P8','P9','P5','N4']):
    connect('U1',ball,'R'+str(11+i),1)
    connect('R'+str(11+i),1,'TP'+str(7+i),1)
for i in range(2):
    for r,p in [('U'+str(4+i),5),('U'+str(5+i),1)]:
        connect(r,p,'R'+str(21+i*3),1)
extra.update(n for n,a,b in todo)
todo.sort(key=lambda item: ['ref125','PROGRAM_B','arm','gap2','DONE','INIT_B','PG1','PG2'].index(item[0]))
connect('R5',1,'R32',1)
connect('U9',15,'R32',2)
for n,a,b in todo:
    print(n,solve(n,a,b) or solve(n,a,b,2),flush=True)
Path('design/control.json').write_text(json.dumps(out))





