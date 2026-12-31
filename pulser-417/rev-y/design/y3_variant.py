import os,sys
from pathlib import Path
assert os.environ.get('Y3_WORK')
folder=Path(__file__).resolve().parent
for name in ['y3','y3_supply','y3_assembly']:
    p=folder/(name+'.py')
    s=p.read_text().replace("'timing/Y3'","'timing/Y3/R13-15'")
    if name=='y3':
        s=s.replace("'10R'","'15R'").replace('0402WGF100JTCE','0402WGF150JTCE').replace('C25077','C25083')
    exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
