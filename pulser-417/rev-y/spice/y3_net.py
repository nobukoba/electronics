from y3 import *
from y3_std import std
import sys
use15='--15' in sys.argv
if use15:std=(*std[:7],15,*std[8:])
s=net(std,3 if use15 else 1,block=(dst/'0.2.inc').read_text())
coil='L1 ac sk0'+s.split('L1 ac sk0')[1].split('LR10')[0]
(Path(os.environ['X_MODELS'])/'coil18.inc').write_text(coil)
s=s.split('L1 ac sk0')[0]+'.include coil18.inc\nLR10'+s.split('LR10')[1]
assert 'Rskin' not in s and 'R10 rx mid 100' in s
(dst/('R13-15/Y3.cir' if use15 else 'Y3.cir')).write_text(s.replace('68NG00D','18NG00 (proxy for 18NG0ZD)').replace('Rev Y1G','Rev Y3').replace('Rmid ','R14 ').replace('Rdrv ','R15 '))
