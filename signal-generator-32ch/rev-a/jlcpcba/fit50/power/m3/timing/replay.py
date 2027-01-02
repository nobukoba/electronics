from pathlib import Path
s=Path('../../route9/acwave.py').read_text().replace('../../../../spice','../../../../../spice').replace('geometry.json','../../route9/geometry.json')
exec(s)
