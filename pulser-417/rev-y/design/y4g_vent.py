from pathlib import Path
import os
import shutil,sys,subprocess
root=Path(__file__).resolve().parents[1]
work=Path(os.environ['Y3_WORK']).resolve()
assert work!=root and (work/'design/parts.py').exists()
assert not os.getenv('Y3_EM_CASE')
src=root/'timing/Y4/gnd/bottom-only'
# Use the Y4 post reliefs, without writing any Y4 reports.
recipe=(root/'design/y4_fit.py').read_text()
def generate(vent):
    dst=work/('vent' if vent else 'plain')
    dst.mkdir()
    for folder in ('compact','em','gerber','design'):
        (dst/folder).mkdir()
    for f in (root/'em').glob('*.py'):
        shutil.copy(f,dst/'em')
    shutil.copy(root/'em/seven.c',dst/'em')
    for f in (work/'design').glob('*.py'):
        shutil.copy(f,dst/'design')
    shutil.copy(src/'Y4G-Bottom-Gerber.zip',dst/'gerber/PP417-Y-single-DRAFT.zip')
    field=dst/'em/whole.py'
    text=field.read_text()
    assert text.count("'SHIELD':3")==1
    field.write_text(text.replace("'SHIELD':3","'GND':3"))
    p=dst/'compact/build.py'
    state={'root':root,'os':os}
    exec(recipe[recipe.index('s=(root/'):recipe.index("(dst/'build.py').write_text")],state)
    s=state['s']
    p.write_text(slots(s) if vent else s)
    subprocess.run([sys.executable,'-c',"from build import make; make('sma')"],cwd=p.parent,check=True)

def slots(s):
    tag='    # No shallow engraving on the SLA wall.'
    assert s.count(tag)==1
    return s.replace(tag,'''    if mode=="sma":
        for x in (4.,6.6,9.2):
            slot=box(x-.7,9.6,H-.2,1.4,9.5,2.)
            for y in (9.6,19.1):
                slot=join(slot,pin(x,y,H-.2,.7,2.))
            lid=cut(lid,slot)''')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Generate the standard SMA enclosure without vents.')
    parser.add_argument('--compare',action='store_true',help='Also build a vented lid for comparison.')
    args=parser.parse_args()
    generate(False)
    if args.compare:
        generate(True)
