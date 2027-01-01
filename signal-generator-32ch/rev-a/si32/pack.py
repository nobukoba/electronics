# Compact evidence archive. Include the full solver inputs and log without absolute paths.
from pathlib import Path
import zipfile,re
here=Path(__file__).resolve().parent
with zipfile.ZipFile(here/'inputs.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted((here/'work').glob('*/*')):
        if (p.name in ['model.xml','solver.log','rail.cir'] or
            (p.name in ['bank.cir','ng.log'] and p.parent.name.endswith('-ac'))):
            s=p.read_text(encoding='utf-8-sig')
            assert not re.search(r'(?i)[A-Z]:[\\/]|kobayash|/Users/',s),p
            z.writestr(p.relative_to(here/'work').as_posix(),s)
