"""First-order screening only, no device models or safety ratings."""
from math import pi, log10, isclose
from pathlib import Path
import csv
limit_vpp = 0.005
V, load, bleed = 1500, 1e-3, 150e6
current = load + V / bleed
assert isclose(current, 1.01e-3)
assert isclose(V/load, 1.5e6)
rows = []
for n in (2, 3, 4):
    for f in (60000, 100000):
        for c in (22,47,100):
            step = current / (f*c*1e-9)
            pp = step*n*(n+1)/2
            sag = step*n*(4*n*n+3*n-1)/6
            rows.append([n,f,c,V/(2*n),pp,sag,20*log10(pp/limit_vpp)])
assert len(rows)==18 and isclose(rows[10][4],1.2893617021276595)
with Path(__file__).with_name("cw.csv").open("w",newline="") as fp:
    w = csv.writer(fp,lineterminator="\n")
    w.writerow("stages,Hz,effective_nF,ideal_no_load_drive_Vpeak,ripple_Vpp,sag_V,required_dB".split(","))
    w.writerows([[round(x,5) for x in row] for row in rows])
for f in (1000,60000,100000):
    R,C = 1e4,1e-8
    gain = (1+(2*pi*f*R*C)**2)**-.5
    print(f"{f} Hz: gain {gain:.5f}, 30 mVpp sine -> {30*gain:.3f} mVpp")
print(f"series drop {current*R:.2f} V, added energy {C*V**2*500:.2f} mJ")
