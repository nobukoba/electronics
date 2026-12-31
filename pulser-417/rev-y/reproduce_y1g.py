"""Offline by default. Rebuild only in a fresh temporary directory."""
import argparse
import csv
import hashlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
D = Path('timing/short5/stability')
COILS = {
    68: 'c7772e7530eee8bfbe080e61c1471a39b3cc0bd8e8ec01f602d7825caa15d666',
    82: '9809d384e053f2350f75ed6ed633ba5450534b5e95199aca5883b206c0e2dd3e',
}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def bom(data):
    refs = {}
    for row in list(csv.reader(io.StringIO(data)))[1:]:
        for ref in row[1].split(','):
            require(ref not in refs, ref)
            refs[ref] = (row[0], row[2], row[3])
    require(len(refs) == 32, 'BOM count')
    return refs


def hardware(d):
    base = d/'Y1G'
    names = ['PP417-Y1G-KiCad.zip', 'PP417-Y1G-shared-SMA-Standard-DRAFT.zip']
    sums = dict(line.split()[::-1] for line in (base/'SHA256SUMS.txt').read_text().splitlines())
    for name in names:
        require(hashlib.sha256((base/name).read_bytes()).hexdigest() == sums[name], name)
        with zipfile.ZipFile(base/name) as z:
            require(z.testzip() is None, name)
    old = bom((d.parent/'Y1S/Y1S-BOM.csv').read_text())
    new = bom((base/'Y1G-BOM.csv').read_text())
    require(old.keys() == new.keys() and [k for k in new if old[k] != new[k]] == ['C9'], 'BOM delta')
    require(old['C9'][2] == 'C1662' and new['C9'][2] == 'C1651'
            and new['L2'][2] == 'C23345' and new['L1'][2] == 'C86135', 'parts')
    with zipfile.ZipFile(base/names[1]) as z:
        require(new == bom(z.read('Y1G-BOM.csv').decode()), 'packed BOM')
        cpl = list(csv.DictReader(io.StringIO(z.read('Y1G-CPL.csv').decode())))
        require(len(cpl) == 32 and {r['Designator'] for r in cpl} == new.keys(), 'CPL')
        with zipfile.ZipFile(io.BytesIO(z.read('Y1G-Gerber.zip'))) as g:
            require(g.namelist() and g.testzip() is None, 'Gerber')
    print('PASS archives, 32 placements, C9 only')
    return new, cpl, (base/'Y1G.cir').read_text()


def rows(d, name):
    with (d/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def nominal(d):
    r, = rows(d, 'release')
    for col, target, tol in [('peak_mV', -799.224, .05), ('width_ns', 3.463, .001),
                             ('positive_mV', 13.827, .05)]:
        require(abs(float(r[col])-target) < tol, col)
    print('PASS nominal', r['peak_mV'], r['width_ns'], r['positive_mV'])


def check(d):
    nominal(d)
    worst = []
    for label in ['seven', 'grid20_760', 'grid20_890', 'grid16_760', 'grid16_890', 'grid16_1020']:
        data = rows(d, 'alt-'+label)
        ids = {(r['case'], r['Z0']) for r in data}
        expected = {('p0_mc%02d' % i, z) for i in range(36) for z in ('48','50','52')}
        require(len(data) == 109 and ids == expected | {('p0','50')}, label)
        for r in data:
            require(float(r['extra10']) == 0 and float(r['pF']) == 5 and
                    (r['Z0'] == '50' or float(r['term'])+float(r['Z0']) == 100), (label,r))
            worst.append(float(r['low_after_reset_mV']))
    require(all(x > -10 for x in worst), 'reset')
    print('PASS Y1G 6 paired sets, worst mV', min(worst))
    for label, count in [('seven',2), ('grid16_1020',4)]:
        data = [r for r in rows(d,'combined-'+label) if r['Z0'] != '50']
        require(len(data) == 72 and sum(float(r['extra10']) > 0 for r in data) == count, label)
    for tag, count in [('',10), ('alt-',2)]:
        data = [r for r in rows(d,'noise-'+tag+'grid20_1020') if 'mc' in r['case']
                and (r['rms_mV'],r['level_abs_mV'],r['hyst_mV']) == ('2','10','0')]
        require(len(data) == len({r['case'] for r in data}) == 36 and
                all(int(r['trials']) == 128 for r in data) and
                sum(int(r['multiple']) for r in data) == count, 'noise '+tag)
    print('PASS Y1S controls and 2 mV RMS noise counts')


def models(fetch):
    sys.path.insert(0, str(ROOT/'spice'))
    from run_models import obtain, SPECS
    cache = Path(os.environ['X_MODELS']).resolve()
    os.environ['X_MODELS'] = str(cache)
    if fetch:
        cache.mkdir(exist_ok=True, parents=True)
    for spec in SPECS[:2]:
        obtain(cache, spec, not fetch)
    for n, digest in COILS.items():
        file = cache/f'LQW18AN{n}NG00.s2p'
        require(hashlib.sha256(file.read_bytes()).hexdigest() == digest, file)


def compare_traces(d):
    import numpy as np
    for h in (20, 16):
        name = f'mc03-grid{h}_1020.csv'
        old, new = [np.loadtxt(folder/name, delimiter=',', skiprows=1)
                    for folder in (ROOT/D,d)]
        require(old.shape == new.shape and np.array_equal(old[:,0], new[:,0]), name)
        error = np.max(np.abs(new[:,1:] - old[:,1:]))
        require(error <= .05, (name, error))
        print('PASS', name, 'max deviation mV', error)


def stability(d):
    pulses = rows(d, 'thermal')
    clocks = rows(d, 'clock')
    require(len(pulses) == 21 and len(clocks) == 9, 'thermal coverage')
    for r in pulses:
        require(r['hits'] == r['drives'] == '1', r)
        for name in ('out_mV','vbe_mV','pin_mV','ic_mA'):
            a,b = (float(r[name+'_pp_'+window+'ns']) for window in ('60_110','110_160'))
            require(0 <= b < a and b < (.001 if name=='ic_mA' else .1), r)
    for r in clocks:
        require(int(r['periods']) >= 3 and float(r['shortest_level_us']) > 20
                and float(r['max_us'])/float(r['min_us']) < 1.02, r)
    for name, result, fields, keys in [
            ('thermal',pulses,['peak_mV','positive_mV'],['temp_C','Q1','Z0','method']),
            ('clock',clocks,['kHz'],['temp_C','RC_sign','rail_V'])]:
        def key(row):
            return tuple(row[k] for k in keys)
        ref = {key(r):r for r in rows(ROOT/D,name)}
        require(len(ref) == len(result) == len(set(map(key,result))),name)
        for r in result:
            for col in fields:
                require(abs(float(ref[key(r)][col])-float(r[col])) < (.01 if col=='kHz' else .5),r)
    print('PASS 21 single-pulse and 9 isolated clock tests')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['check','smoke','cad','thermal','full','fab','fab-check'])
    p.add_argument('--fetch-ti', action='store_true')
    args = p.parse_args()
    reference = hardware(ROOT/D)
    check(ROOT/D)
    stability(ROOT/D)
    if args.mode == 'fab-check':
        subprocess.run([sys.executable,'spice/fab_report.py','--check'],cwd=ROOT,check=True)
        return
    if args.mode == 'check':
        return
    if args.mode != 'cad':
        models(args.fetch_ti)
    work = Path(tempfile.mkdtemp(prefix='pp417-'))
    print('Work directory:', work, flush=True)
    files = subprocess.check_output(['git','ls-files','-z','--','.'], cwd=ROOT)
    for name in files.decode().split('\0'):
        if name and not name.startswith(D.as_posix()+'/'):
            (work/name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT/name, work/name)
    d = work/D
    d.mkdir(parents=True)
    env = dict(os.environ, PYTHONUTF8='1', PYTHONOPTIMIZE='0')
    def run(*cmd):
        print('>', *cmd, flush=True)
        subprocess.run([sys.executable,*cmd], cwd=work, env=env, check=True)
    if args.mode in ('cad','full','fab'):
        run('design/timing_variant.py','--guard5')
        require(hardware(d) == reference, 'rebuilt BOM/CPL/deck')
        if args.mode == 'cad':
            return
    else:
        (d/'Y1G').mkdir()
        shutil.copyfile(ROOT/D/'Y1G/Y1G.cir', d/'Y1G/Y1G.cir')
    if args.mode == 'fab':
        run('design/timing_variant.py','--fab')
        run('design/fab_drc.py')
        # Only the header is used by fab.py.
        (d/'thermal.csv').write_text((ROOT/D/'thermal.csv').read_text().splitlines()[0]+'\n')
        run('-c', "import sys;sys.path.insert(0,'spice');from stable_em import checks;"
            "checks(.2);checks(.16)")
        for script in ['fab_tune','fab_adjust','fab_adjust r7','fab','fab_internal','fab_mesh',
                       'fab_traces','fab_plot','fab_report']:
            name,*params=script.split()
            run('spice/'+name+'.py',*params)
        return
    if args.mode in ('thermal','full'):
        run('spice/clock_test.py')
        run('spice/thermal.py')
        stability(d)
        if args.mode == 'thermal':
            return
    run('spice/test_stable.py')
    run('timing/tests/test_measure.py')
    if args.mode == 'smoke':
        for file in (ROOT/D).glob('*.csv'):
            if not file.stem.startswith(('summary','release','mc03','em','energy')):
                shutil.copyfile(file, d/file.name)
        run('spice/stable_report.py')
        run('-c', "import sys;sys.path.insert(0,'spice');from stable_em import checks;"
            "checks(.2);checks(.16);from stable_verify import release;release()")
        nominal(d)
    else:
        for line in ['stable','stable_em 0.2','stable_stress seven','stable_tune','stable_alt',
                     'stable_noise grid20_1020','stable_verify','stable_fine','stable_report']:
            script, *params = line.split()
            run('spice/'+script+'.py',*params)
        check(d)
    run('spice/stable_fig.py','grid20_1020','grid16_1020')
    require((d/'comparison.png').is_file(), 'waveform')
    compare_traces(d)


if __name__ == '__main__':
    main()
