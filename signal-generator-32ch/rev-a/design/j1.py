"""Verify PCB-side KEL layout. Write a fresh worksheet or check a completed copy."""
import argparse,csv,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def contacts():
    pads={int(p): (net,x,y) for r,p,net,x,y,*_ in json.loads((root/'design/copper.json').read_text())['pads'] if r=='J1' and p}
    if set(pads)!=set(range(1,69)):raise ValueError('J1 contacts')
    for i in range(68):
        net,x,y=pads[i+1]
        col=i//2
        expected='GND' if col<2 else 'CH%02d_%s'%(col-2,'PN'[i%2])
        if (net!=expected or abs(x-(64.685-1.27*((col-1)%34)))>1e-5 or
            abs(y-(61.69+[0,3.81,1.905,5.715][i%4]))>1e-5):
            raise ValueError(f'Check J1 pin {i+1}')
        yield [str(i+1),net,str(x),str(y)]
def check(rows):
    rows=list(rows)
    if len(rows)!=68:raise ValueError('Expected 68 contacts')
    far=set()
    for ref,row in zip(contacts(),rows):
        if len(row)!=8 or row[:4]!=ref:raise ValueError('Worksheet mismatch at '+ref[0])
        pin,net,continuity,source=row[4:]
        if not pin.isdigit() or not 1<=int(pin)<=68 or int(pin) in far:raise ValueError('Missing or duplicate far pin at '+ref[0])
        far.add(int(pin))
        if net!=ref[1] or continuity!='OK' or not source.strip():raise ValueError('Unverified contact '+ref[0])
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--verify',type=Path)
    args=ap.parse_args()
    header='J1 provisional_net x_mm y_mm far_pin receiver_net continuity source'.split()
    if args.verify:
        with args.verify.open(encoding='utf-8-sig') as f:
            reader=csv.reader(f)
            if next(reader)!=header:raise ValueError('Invalid header')
            check(reader)
        print('Worksheet consistent. Does not verify actual hardware.')
    else:
        rows=list(contacts())
        with (root/'bench/J1-template.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(header)
            w.writerows(row+['']*4 for row in rows)
        print('68 PCB contacts checked. Cable and receiver UNKNOWN.')
