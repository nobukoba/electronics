"""Trial slim finger opening for Y4G, default 0.20 mm SMA. Run on a fresh export."""
from pathlib import Path
from y4g_vent import generate, work
import subprocess, sys
generate(False,tight=True)
p=work/'plain/compact/build.py'
s=p.read_text()
start=s.index('    bottom=2.13')
end=s.index('    # No shallow engraving',start)
s=s[:start]+'''    # Continuous seam near the PCB underside. Keep lower bosses at 3.50.
    base=cut(base,box(-1,-1,3.45,L+2,W+2,H))
    lid=cut(rounded(3.60,H+1.30-3.60),box(1.1,1.15,3.40,L-2.2,W-2.3,H-3.40))
    jack=box(-1,11.25,2.13,4,6.90,6.90)
    base=cut(base,jack)
    lid=cut(lid,jack)
    sx=x0+placed['SW1'][2]
    sy=W-y0-placed['SW1'][3]
    # Rounded port, 6.40 x 4.30, centre Z=3.05. Closed lower lip.
    def capsule(r):
        a=box(sx-1.05,-.5,3.05-r,2.1,2.,2*r)
        for dx1 in (-1.05,1.05):
            a=join(a,pin(sx+dx1,-.5,3.05,r,2.,(0,1,0)))
        return a
    opening=capsule(2.15)
    base=cut(base,opening)
    lid=cut(lid,opening)
''' +s[end:]
s=s.replace('probe=pin(sx+u,-3,zb-.75,2,3+tip','probe=pin(sx+u,-3,3.05,2,3+tip')
s=s.replace('4 mm gauge, relief depth 1.30 mm','4 mm gauge at Z=3.05, 0.90 mm lower lip')
p.write_text(s)
subprocess.run([sys.executable,'-c',"from build import make; make('sma')"],cwd=p.parent,check=True)
