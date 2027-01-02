from pathlib import Path
s=Path('sweep.py').read_text()
s=s.replace("for c in [0,4.7,10,22]:","for R in [.10,.15,.22,.33,.47]:\n   c=10").replace("R36 o damp .22","R36 o damp {R}").replace("passive+='R36","passive+=f'R36").replace("**2/.22","**2/R").replace("w.writerow(row)","w.writerow([R]+row)").replace("C77_uF k","R C77_uF k").replace("'sweep.csv'","'damping.csv'")
exec(s)
