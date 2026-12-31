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
def generate(vent,legacy=False):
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
    p.write_text(slots(s) if vent else (s if legacy else close_fit(s)))
    subprocess.run([sys.executable,'-c',"from build import make; make('sma')"],cwd=p.parent,check=True)

def close_fit(s):
    # SMA envelope y=11.45..17.95, z=2.33..8.83. Gaps 0.40 all round.
    changes=[
        ('bottom=1.65','bottom=1.93'),
        ('-1,10.4,bottom,4,8.6','-1,11.05,bottom,4,7.30'),
        ('0,10.7,9.45,1.1,8,H-9.4','0,11.35,9.23,1.1,6.70,H-9.18'),
        ('top=length+(.60','top=length+(1.55'),
        ('seat=2.50','seat=2.65'),
        ('assert 0 < tip < seat-1.6 and zb-seat>=1','assert tip>0 and seat-tip>=1.1-1e-6 and zb-seat>=.85-1e-6'),
        ('lid=join(lid,foot)',"""if x>x0+5:
            foot=join(foot,pin(x,y,9.90,2.60,H-9.90))
        lid=join(lid,foot)"""),
        ('pin(x,y,top-.10,2.3,2)','pin(x,y,top-.10,2.2,2)'),
    ]
    for old,new in changes:
        assert s.count(old)==1,old
        s=s.replace(old,new)
    return s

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
    parser.add_argument('--compare',action='store_true',help='Reproduce the historical pair of enclosures for the EM comparison.')
    args=parser.parse_args()
    generate(False,legacy=args.compare)
    if args.compare:
        generate(True)
