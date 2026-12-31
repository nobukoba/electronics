from y4_local import *
s=with_local(3,-1,'nom',0,(dst/'0.2.inc').read_text())
coil='L1 ac sk0'+s.split('L1 ac sk0')[1].split('LR10')[0]
(Path(os.environ['X_MODELS'])/'coil18-y4.inc').write_text(coil)
s=s.split('L1 ac sk0')[0]+'.include coil18-y4.inc\nLR10'+s.split('LR10')[1]
s='PP417 Rev Y4 3 m simulation. U5 in steady state.\n'+s[s.index('.include SN74'):]
s=s.replace('Rmid ','R14 ').replace('Rdrv ','R15 ').replace('method=gear','method=trap')
assert 'Rskin' not in s and 'R10 rx mid 100' in s
assert all(a in s for a in ['R11 rbnode base 270','C16 cc16 0 12p','Suv en','R13 pz out 15'])
(dst/'Y4.cir').write_text(s)
