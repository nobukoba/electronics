"""Geometric alignment budget for a square 6.50 mm SMA body. Run from rev-y."""
import csv, math
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'timing/Y4/gnd/bottom-only/case/gap020'
out.mkdir(exist_ok=True)
with (out/'alignment.csv').open('w',newline='') as f:
    rows=csv.writer(f,lineterminator='\n')
    rows.writerow(['opening_mm','width_loss_mm','rotation_deg','max_abs_offset_per_axis_mm'])
    for opening in (6.9,7.1):
        for loss in (0,.1,.2):
            for angle in (0,.5,1,2):
                t=math.radians(angle)
                projected=6.5*(math.cos(t)+math.sin(t))
                rows.writerow([opening,loss,angle,round((opening-loss-projected)/2,4)])
