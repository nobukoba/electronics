"""Rebuild the candidate constraints from the AMD package file."""
from pathlib import Path
import csv,re,io,zipfile,urllib.request
root=Path(__file__).parent
cache=root/'work'
cache.mkdir(exist_ok=True)
f=cache/'s7all.zip'
if not f.exists():
    urllib.request.urlretrieve('https://download.amd.com/adaptive-socs-and-fpgas/developer/adaptive-socs-and-fpgas/package-pinout-files/s7packages/s7all.zip',f)
z=zipfile.ZipFile(f)
part=z.read(next(n for n in z.namelist() if n.lower().endswith('xc7s15ftgb196pkg.txt'))).decode('ascii')
pins={a[0]:a[1] for line in part.splitlines() if len(a:=line.split())>1 and re.fullmatch('[A-HJ-NP][0-9]+',a[0])}
assert len(pins)==196
rows={(int(r['bank']),int(r['pair'])):r for r in csv.DictReader(open(root.parent/'spartan7-pairs.csv'))}
reserved={'ref125':'G11','arm':'P5','gap2':'N4','rx_future':'M5','tx_future':'M4',
          'D00':'B11','D01':'B12','D02':'D10','D03':'C10','FCS_B':'C11','PUDC_B':'B10','CCLK':'A8','CFGBVS':'N7'}
assert 'MRCC' in pins['G11'] and len(reserved)==len(set(reserved.values()))
out=['# XC7S15-2FTGB196C, VCCO_0/14/34 = 2.5 V',
     'set_property CFGBVS VCCO [current_design]','set_property CONFIG_VOLTAGE 2.5 [current_design]']
for name,pin in list(reserved.items())[:3]:
    out.append(f'set_property -dict {{PACKAGE_PIN {pin} IOSTANDARD LVCMOS25}} [get_ports {name}]')
out+=['set_property -dict {PACKAGE_PIN M5 IOSTANDARD LVCMOS25} [get_ports uart_rx]',
      'set_property -dict {PACKAGE_PIN M4 IOSTANDARD LVCMOS25} [get_ports uart_tx]',
      'set_false_path -to [get_ports uart_tx]','create_clock -name ref125 -period 8.000 [get_ports ref125]',
      'set_false_path -from [get_ports {arm gap2 uart_rx}]']
used=set(reserved.values())
with open(root/'pinout.csv','w',newline='') as data:
    w=csv.writer(data)
    w.writerow('ch bank pair P N P_function N_function'.split())
    for bank,order in [(14,[4,5,11,8,7,10,9,14,17,18,16,20,21,22,23,24]),
                       (34,[20,21,22,18,16,17,15,9,8,7,10,1,3,5,2,4])]:
        assert len(order)==16
        for j,i in enumerate(order):
            ch=j+16*(bank==34)
            r=rows[bank,i]
            for s in 'pn':
                pin=r[s+'_pin']
                assert pin not in used and pins[pin]==r[s+'_name']
                assert re.fullmatch(f'IO_L{i}{s.upper()}_.*_{bank}',pins[pin])
                assert not any(x in pins[pin] for x in ['VREF','MRCC','FCS','PUDC','MOSI','EMCCLK'])
                used.add(pin)
                out.append(f'set_property -dict {{PACKAGE_PIN {pin} IOSTANDARD LVDS_25}} [get_ports {{out_{s}[{ch}]}}]')
            w.writerow([ch,bank,i,r['p_pin'],r['n_pin'],r['p_name'],r['n_name']])
assert len(used)==64+len(reserved)
(root/'sg32.xdc').write_text('\n'.join(out)+'\n')
(root/'reserved.csv').write_text('role,pin,function\n'+''.join(f'{k},{v},{pins[v]}\n' for k,v in reserved.items()))
print('PASS: 196 balls, 32 unique P/N pairs, no reserved signal collisions')


