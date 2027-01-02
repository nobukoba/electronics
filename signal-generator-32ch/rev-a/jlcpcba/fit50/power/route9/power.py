from pathlib import Path
s=Path('../route8/evaluation/sweep.py').read_text(encoding='utf-8-sig')
s=s.replace("passive=cap(71,'raw',1)", "passive=(f'R38 raw dam {r38}\\n'+cap(78,'dam',c78) if c78 else '')+cap(71,'raw',1)").replace('damp .22','damp {r36}').replace("+f'R4", "+f'R4").replace('/.22','/r36')
s=s.replace("i(Vmon) v(damp)","i(Vmon) v(damp) i(Lc) "+'v(dam)').replace('t,raw,soft,o,i,damp=', 't,raw,soft,o,i,damp,line,dam=').replace('max((o-damp)**2/r36)', 'max((o-damp)**2/r36),max(line),max((raw-dam)**2/r38),np.trapezoid((raw-dam)**2/r38,t)*1000')
s=s.replace('R36pkW','R36pkW lineA R38pkW R38mJ').replace('C77_uF k','R38 C78 R36 C77_uF k').replace("for c in [0,4.7,10,22]:","for r38,c78,r36 in options:").replace('row=run(Path(td),c,*args)','row=[r38,c78,r36]+run(Path(td),10,*args)').replace("'sweep.csv'","'power.csv'")
options=[(1,10,.22),(1,10,.33),(1,10,.47),(1,10,.1),(.68,10,.22),(1,22,.22)]
exec(s)
