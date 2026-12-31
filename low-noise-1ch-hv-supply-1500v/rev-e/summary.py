import csv
from pathlib import Path
root = Path(__file__).resolve().parent
rows = {}
for file in sorted(root.glob('*.csv')):
    if file.stem in ('pd', 'results') or file.stem.endswith('-trace'):
        continue
    with file.open() as stream:
        row, = csv.DictReader(stream)
    assert file.stem == row['case']
    rows[file.stem] = row
assert len(rows) == 30
for mode in ('release','fbopen'):
    off, on, dump = (float(rows[n]['maxhv']) for n in
                     (mode+'0', mode+('1' if mode=='release' else ''), mode+'D'))
    assert off > on > dump
with (root / 'results.csv').open('w', newline='') as stream:
    out = csv.DictWriter(stream, fieldnames=rows['rated'].keys(), lineterminator='\n')
    out.writeheader()
    out.writerows(rows.values())
