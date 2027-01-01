"""Run after all 7 excitations finish. Use Y3_WORK=case export directory."""
import y4_board as y
import y4_local as loc
import y4_edges as edges
import sys, shutil, csv
from pathlib import Path

name=sys.argv[1]
mesh={'fine':'0.2','coarse':'0.25','plain':'0.25'}[name]
folder='Y4/gnd/bottom-only/'+('final/' if '--gap020' in sys.argv else 'validation/')+name
dst=Path(__file__).resolve().parents[1]/'timing'/folder
y.dst=loc.dst=edges.dst=dst
y.label='local'+mesh
y.active=loc.with_local
if __name__=='__main__':
    dst.mkdir(exist_ok=True,parents=True)
    shutil.copy(dst.parents[2]/'local4.csv',dst/'local4.csv')
    y.block=y.extract_grid(mesh)
    jobs=[(j,5,3,15) for j in range(103) if name=='fine' or j in (9,45,52,97)]
    if name=='fine':
        jobs.extend((j,10,3,15) for j in range(103) if y.cases[j][1]==3)
    prefix='../'+folder+'/'
    y.batch(prefix+'grid.csv',y.run,jobs,'idx length Z0 temp Q1 mc local rail requested_ps pF cell ESR '+y.fields+' v25 v100 tail absolute late drives fail025 fail050 fail100 method')
    with (dst/'grid.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len(jobs)
    if name=='fine':
        checks=[(int(row['idx']),int(row['pF']),m,h) for row in rows if row['drives']!='1' for m,h in [('trap',int(row['requested_ps'])),('trap',2),('gear',5)]]
        if checks:
            y.batch(prefix+'edges.csv',edges.check,checks,'idx pF method ps drives times_ns be500 hits min_mV logicAfter80_mV')
else:
    y.block=(dst/(mesh+'.inc')).read_text()
