from pathlib import Path
s=Path('power.py').read_text(encoding='utf-8-sig')
s=s[:s.index('options=')]+"""options=[(1,0,.22),(1,10,.47)]
s=s.replace('tran .2u 8m','tran .02u 8m').replace('power.csv','fine.csv').replace('v(dam)',"{'v(dam)' if c78 else 'v(raw)'}")
exec(s)
"""
exec(s)
