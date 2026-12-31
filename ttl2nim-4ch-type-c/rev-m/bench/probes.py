"""KiCad 10 Python. Existing Rev M pad centers viewed from the top, mm from PCB lower left."""
from pathlib import Path
import csv,pcbnew
root=Path(__file__).resolve().parent
board=pcbnew.LoadBoard(str(root.parent/'pcb/ttl2nim-4ch-type-c.kicad_pcb'))
with (root.parent/'schematics/connections.csv').open(encoding='utf-8-sig') as f:
    nets={(r['Reference'],r['Pin']):r['Net'] for r in csv.DictReader(f)}
with (root/'probes.csv').open('w',newline='') as f:
    out=csv.writer(f)
    out.writerow(['ref','pad','net','x_mm','y_mm','use'])
    def point(ref,num,mode):
        terminal=board.FindFootprintByReference(ref).FindPadByNumber(str(num))
        net=terminal.GetNetname()
        assert nets[ref,str(num)]==net
        pos=terminal.GetPosition()
        out.writerow([ref,num,net,round(pcbnew.ToMM(pos.x)-89.30,3),round(100.50-pcbnew.ToMM(pos.y),3),mode])
    point('C1',2,'GND')
    for ref in ('R5','C1','C3','C5','C6','C7','C4'):
        point(ref,1,'DC')
    for ch in range(1,5):
        for prefix,index,pad in [('R',5,1),('C',5,1),('R',2,1),('R',4,1),('R',4,2)]:
            point(f'{prefix}{ch}{index}',pad,'diagnostic')
