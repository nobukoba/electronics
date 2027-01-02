from pathlib import Path
s=Path('sweep.py').read_text()
exec(s.replace('tran .2u 8m','tran .02u 8m').replace("'sweep.csv'","'fine.csv'").replace('for c in [0,4.7,10,22]:','for c in [10]:'))
