"""Download pinned model files to a local cache, then run Rev Y in ngspice."""
import argparse
import hashlib
import html
import http.cookiejar
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
TOSHIBA = 'https://toshiba.semicon-storage.com/info/docget.jsp'
PAGE = TOSHIBA + '?did=56044&displang=en&prodName=SSM3K35AMFV'
SPECS = [
    ('SN74LVC1G08.cir', 'SN74LVC1G08 Y A B VCC AGND', '6cee61202391502ad5b8fe2a3ac2150255f4713bc99c029d526890026695b282', 'https://www.ti.com/lit/zip/scem642'),
    ('SN74LVC1G132.cir', 'SN74LVC1G132 Y A B VCC AGND', 'e9cfc3a7587034de3fd4603ca8fd36863ddfd4138c9788b7246cbef9c67f1aba', 'https://www.ti.com/lit/zip/scem636'),
    ('SSM3K35AMFV.lib', 'NMOS_SSM3K35AMFV 1 2 3', 'ceb29d66d33293576dce2b115f66c3ad50e92bc28838ad324241d23d405f645f', 'https://toshiba.semicon-storage.com/info/docget.jsp?did=56044&displang=en&prodName=SSM3K35AMFV'),
]
LIMIT = 2_000_000


class VendorRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        dest = urllib.parse.urlsplit(newurl)
        if dest.scheme != 'https' or dest.hostname != urllib.parse.urlsplit(req.full_url).hostname:
            raise ValueError('Unexpected redirect. Check the vendor URL.')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def get(client, url, referer=None):
    request = urllib.request.Request(url)
    if referer:
        request.add_header('Referer', referer)
    with client.open(request, timeout=40) as r:
        data = r.read(LIMIT+1)
    if len(data) > LIMIT:
        raise ValueError('Unexpected download size.')
    return data


def toshiba(client):
    page = get(client, PAGE).decode('utf-8', errors='replace')
    frame = 'cautionFrame.jsp?DCid=21&lang=en'
    if not all(x in page for x in (frame, "name='agreement' value='56044'", "name='downloadBtn'", "name='consent'")):
        raise ValueError('Toshiba download page changed. See ' + PAGE)
    raw = get(client, urllib.parse.urljoin(PAGE, frame), PAGE).decode('utf-8', errors='replace')
    terms = html.unescape(re.sub('<[^>]+>', ' ', raw)).strip()
    if len(terms) < 300:
        raise ValueError('Could not display terms. See ' + PAGE)
    print(PAGE, '\n', terms)
    if input('Read and accept Toshiba terms for SSM3K35AMFV? Type AGREE to download: ').strip() != 'AGREE':
        raise SystemExit('Cancelled. Toshiba model not requested.')
    fields = dict(consent='on', agreement='56044', did='56044', prodName='SSM3K35AMFV', downloadBtn='Download')
    return get(client, TOSHIBA + '?' + urllib.parse.urlencode(fields), PAGE)


def obtain(folder, spec, offline):
    name, _, expected, url = spec
    path = folder / name
    if path.exists():
        if path.stat().st_size > LIMIT or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f'Unrecognized model, left untouched: {path}. Use a clean --cache or review manually.')
        print('Verified cache:', name)
        return
    if offline:
        raise ValueError(f'Missing offline model: {name}')
    client = urllib.request.build_opener(VendorRedirect(), urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    print('Requesting', url, flush=True)
    archive = toshiba(client) if url == PAGE else get(client, url)
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        info = z.getinfo(name)
        if info.file_size > LIMIT:
            raise ValueError('Unexpected model size.')
        data = z.read(info)
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'New or invalid vendor file: {name}. Review before use.')
    with path.open('xb') as out:
        out.write(data)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cache', type=Path, default=Path(os.getenv('X_MODELS') or Path.home()/'PP417-models'))
    ap.add_argument('--offline', action='store_true', help='only use previously verified files')
    ap.add_argument('--mos', action='store_true', help='include optional Toshiba comparison (interactive consent on first download)')
    ap.add_argument('--full', action='store_true', help='also regenerate sweeps and plot in a new results folder outside Git')
    ap.add_argument('--cable', action='store_true', help='run 72 cable, connector and termination tests with plots')
    ap.add_argument('--em',choices=('0.16','0.2'),help='fit and run SMA EM two-port, grid in mm')
    args = ap.parse_args()
    folder = args.cache.expanduser().resolve()
    if folder.is_relative_to(HERE.parents[2]):
        ap.error('Choose a model cache outside the electronics repository.')
    exe = os.getenv('NGSPICE') or shutil.which('ngspice') or shutil.which('ngspice_con')
    if not exe and os.name == 'nt':
        exe = r'C:\Program Files\ngspice-41\bin\ngspice_con.exe'
    if not exe or not shutil.which(exe):
        ap.error('Set NGSPICE to the console executable path.')
    import numpy
    if args.full or args.cable or args.em:
        from PIL import ImageFont
        ImageFont.truetype('arial.ttf', 16)
    folder.mkdir(parents=True, exist_ok=True)
    print('Cache:', folder)
    for spec in SPECS[:3 if args.mos else 2]:
        obtain(folder, spec, args.offline)
    env = dict(os.environ, NGSPICE=str(Path(shutil.which(exe)).resolve()), X_MODELS=str(folder),
               PYTHONDONTWRITEBYTECODE='1')
    def run(script, *flags):
        subprocess.run([sys.executable, '-u', str(HERE/script), *flags], env=env, check=True)
    run('check_models.py', *(['--mos'] if args.mos else []))
    if args.full or args.cable or args.em:
        dest = Path(tempfile.mkdtemp(prefix='results-', dir=folder))
        print('Results:', dest, flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)/'rev-y'/'spice'
            work.mkdir(parents=True)
            scripts = []
            if args.full:
                reference = Path(tmp)/'rev-v'/'spice'
                reference.mkdir(parents=True)
                shutil.copy(HERE.parent.parent/'rev-v'/'spice'/'shared.csv', reference)
                scripts.extend(('opt.py', 'corners.py', 'dual.py', 'alternates.py', 'audit.py', 'plot.py'))
            if args.cable:
                scripts.extend(('cable.py', 'cable_plot.py', 'delay_test.py'))
            for src in [HERE/'Y.cir', *HERE.glob('*.py')]:
                shutil.copy(src, work)
            if args.em:
                em = work.parent/'em'
                em.mkdir()
                for file in ['touchstone.py',f'sma{args.em}.s2p',f'ports{args.em}.csv']:
                    shutil.copy(HERE.parent/'em'/file,em)
                scripts.extend(('fit_sma.py','verify_sma.py','linked.py','robust_sma.py','scope_sma.py','plot_sma.py'))
            for script in scripts:
                flags = []
                if script=='linked.py':flags=['old',args.em]
                elif script.endswith('_sma.py'):flags=[args.em]
                with (dest/(script+'.log')).open('w') as log:
                    print('Running', script, flush=True)
                    subprocess.run([sys.executable, '-u', str(work/script), *flags], env=env, check=True, stdout=log)
                for file in [*work.glob('*.csv'), *work.glob('*.png'), *work.glob('*.npz'), *work.glob('*.inc'), *work.glob('Y-sma*.cir')]:
                    shutil.copy(file, dest)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ImportError, ValueError, EOFError, KeyError, zipfile.BadZipFile, subprocess.CalledProcessError) as err:
        sys.exit(f'Failed: {err}. See spice/README.md for manual setup.')
