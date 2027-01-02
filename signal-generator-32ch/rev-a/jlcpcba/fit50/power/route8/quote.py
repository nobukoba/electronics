"""Run using KiCad 10 Python in ROUTE8B. Keep native copper planes and separate drills."""
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
src=Path('export_dfm.py').read_text(encoding='utf-8-sig')
src=src[:src.index("        if kind=='NPTH':")] + """        files.append(f)
    assert len(files)==14
    with zipfile.ZipFile('SG32-ROUTE8B-QUOTE.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for f in files:archive.write(f,f.name)
"""
exec(compile(src,'export_dfm.py','exec'))
