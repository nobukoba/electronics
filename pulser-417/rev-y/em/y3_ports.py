# Run exclusively in the Y3 export workspace. Use distinct NPZ names for the corners.
from pathlib import Path
import sys
p=Path(__file__).with_name('y2_ports.py')
source=p.read_text()
source=source.replace("exec(compile(s,str(p),'exec'))","")
exec(compile(source,str(p),'exec'))
s=s.split("if __name__=='__main__':")[0]
exec(compile(s,str(p),'exec'))
if sys.argv[2]=='wide':run(.25,'wide',board=1.44,dk=4.6,width_scale=1.2)
elif sys.argv[2]=='thin':run(.25,'thin',board=1.76,dk=4.,width_scale=.8)
else:run(float(sys.argv[2]))
