"""Read vendor files outside the repository and run a single pulse without writing tracked files."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--mos', action='store_true', help='also test the optional Toshiba MOSFET on the current Rev X network')
args = parser.parse_args()
if not os.getenv('X_MODELS'):
    parser.error('Set X_MODELS to the folder containing the extracted files.')
folder = Path(os.environ['X_MODELS']).expanduser().resolve()
if not shutil.which(os.environ.get('NGSPICE', 'ngspice')):
    parser.error('Set NGSPICE to the full executable path.')
specs = [
    ('SN74LVC1G08.cir', 'SN74LVC1G08 Y A B VCC AGND', '6cee61202391502ad5b8fe2a3ac2150255f4713bc99c029d526890026695b282'),
    ('SN74LVC1G132.cir', 'SN74LVC1G132 Y A B VCC AGND', 'e9cfc3a7587034de3fd4603ca8fd36863ddfd4138c9788b7246cbef9c67f1aba'),
]
if args.mos:
    specs.append(('SSM3K35AMFV.lib', 'NMOS_SSM3K35AMFV 1 2 3', 'ceb29d66d33293576dce2b115f66c3ad50e92bc28838ad324241d23d405f645f'))
for name, pins, expected in specs:
    file = folder / name
    if not file.is_file():
        parser.error(f'Missing {file}')
    data = file.read_bytes()
    lines = data.decode('ascii', errors='replace').splitlines()
    if not any(' '.join(line.split()).upper() == '.SUBCKT ' + pins for line in lines):
        parser.error(f'Check subcircuit name and pin order in {name}')
    digest = hashlib.sha256(data).hexdigest()
    print(name, 'reference SHA256 OK' if digest == expected else 'different version or line endings: ' + digest)

import simulate
simulate.models = folder

def report(label, params):
    m = simulate.run((label, params))
    if m is None:
        raise SystemExit('Incomplete transient analysis')
    print(f'{label}: {-m[0]:.3f} mV, FWHM {m[1]:.4f} ns, reversal {m[4]:.3f} mV')
    return m

for name, params, source in [('Standard', {}, 'corners.csv'), ('Dual', {'dual': 1}, 'dual.csv')]:
    m = report(name, dict(params, step=2))
    with (simulate.here / source).open() as f:
        ref = next(r for r in simulate.csv.DictReader(f) if r['case'] == 'fine')
    if abs(m[0]-float(ref['peak_mV'])) > 1 or abs(m[1]-float(ref['width_ns'])) > .02:
        raise SystemExit('Outside reproduction tolerance (1 mV, 0.02 ns). Check version and models.')
if args.mos:
    with tempfile.TemporaryDirectory() as td:
        s = (simulate.here / 'X.cir').read_text()
        line = 'Q1 sink base src Q3356'
        if s.count(line) != 1:
            raise SystemExit('Review the Q1 connection before using the optional model.')
        s = s.replace(line, '.include "' + (folder / 'SSM3K35AMFV.lib').as_posix() + '"\nXmos sink base src NMOS_SSM3K35AMFV')
        s = re.sub(r'(?m)^\.model Q3356 .*$', '', s)
        simulate.here = Path(td)
        (simulate.here / 'X.cir').write_text(s, encoding='utf-8')
        report('MOS comparison (330 ohm)', {'R11':330, 'step':2})
