"""Rev MG passive rail transfer functions. See power_filter.md for assumptions."""
import csv
from pathlib import Path
import numpy as np
from ng import run


def sweep(option, scale, excitation):
    split = option == 'split'
    branch = 4.7 if option == 'bulk' else 1
    pump = 'pump' if split else 'vusb'
    net = ['Vbus port 0 dc 5 ac 1'] if excitation == 'port' else [
        'Rsrc 0 wire 0.2', 'Lwire wire port 0.5u']
    net += ['R5 port vusb 1', 'R9 port vusb 1',
            'R6 vusb vcmp 1', 'R7 vusb vamp 1',
            'R3 vcmp vref 20k', 'R4 vref 0 10k', 'R8 vraw vneg 1',
            f"Vraw vraw 0 dc -4.65 ac {int(excitation == 'raw')}",
            f"Ipump {pump} 0 dc 0 ac {int(excitation == 'pump')}"]
    caps = [('vusb', 4.7), ('vcmp', branch), ('vamp', branch),
            ('vref', .1), ('vraw', 10), ('vneg', 4.7)]
    if split:
        net.append('Rsplit port pump 0.5')
        caps.append(('pump', 4.7))
    for rail in ('vcmp', 'vamp', 'vneg', 'vref'):
        caps.extend([(rail, .1)] * 4)
    for i, (rail, uf) in enumerate(caps):
        effective = uf * scale if uf >= 1 else uf
        net += [f'Re{i} {rail} a{i} 0.035', f'Le{i} a{i} b{i} 0.6n',
                f'C{i} b{i} 0 {effective}u']
    freq, *rails = run('\n'.join(net), 'ac dec 100 10 10Meg',
                       'frequency vusb vcmp vamp vref vneg')
    assert len(freq) == 601 and np.isfinite(rails).all()
    for hz in (100, 1000, 10000, 100000, 1000000, 1700000, 2000000, 2300000, 10000000):
        yield [option, scale, excitation, hz] + [
            f'{100*np.interp(hz, freq.real, abs(v)):.7g}' for v in rails]


if __name__ == '__main__':
    with Path(__file__).with_suffix('.csv').open('w', newline='') as file:
        out = csv.writer(file, lineterminator='\n')
        out.writerow('option scale source Hz VUSB_mVpp VCMP_mVpp VAMP_mVpp VREF_mVpp VNEG_mVpp'.split())
        for option in ('pcb', 'bulk', 'split'):
            for scale in (1, .5):
                for source in ('port', 'pump', 'raw'):
                    out.writerows(sweep(option, scale, source))
