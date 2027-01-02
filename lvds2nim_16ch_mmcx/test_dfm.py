from pathlib import Path
import tempfile,subprocess,sys,shutil,json,collections
cli=sys.argv[1] if len(sys.argv)>1 else 'kicad-cli'
with tempfile.TemporaryDirectory() as t:
 d=Path(t)
 for p in ['lvds16.kicad_pro','lvds16.kicad_pcb','lvds16.kicad_dru','fp-lib-table','LocalDC.pretty']:
  (shutil.copytree if Path(p).is_dir() else shutil.copy)(p,d/p)
 def run(name):
  subprocess.run([cli,'pcb','drc','--format','json','-o',name+'.json','lvds16.kicad_pcb'],cwd=d,check=True)
  v=json.loads((d/(name+'.json')).read_text('utf8'))['violations']
  print(name,collections.Counter((a['type'],a['severity']) for a in v),flush=True)
  return v
 pcb=d/'lvds16.kicad_pcb'
 board=pcb.read_bytes()
 assert board.count(b'(drill oval 0.65 1.3)')==4
 pcb.write_bytes(board.replace(b'(drill oval 0.65 1.3)',b'(drill oval 0.60 1.20)').replace(b'(width 0.16)',b'(width 0.12)',1).replace(b'(size 0.6)',b'(size 0.52)',1).replace(b'(size 1.1 1.7)',b'(size 0.80 1.70)',1))
 v=run('fault')
 assert sum('JLCDFM plated slot width' in a['description'] for a in v)==4,v[:1]
 assert any(a['type']=='track_width' for a in v)
 print([a['description'] for a in v if a['severity']=='error'][:9])
 assert any('Stock F through via' in a['description'] for a in v)
 assert any('JLC PTH ring' in a['description'] for a in v)
 pcb.write_bytes(board.replace(b'(drill oval 0.65 1.3)',b'(drill oval 0.65 1.29)'))
 assert sum('JLC plated slot aspect' in a['description'] for a in run('aspect'))==4
 rules=d/'lvds16.kicad_dru'
 saved=rules.read_bytes()
 common=Path('../JLC-multilayer-1oz.kicad_dru').read_bytes()
 assert saved.split(b'# Local design')[0].splitlines()==common.split(b'(rule "JLC multilayer plated slot width"')[0].splitlines()
 rules.write_bytes(common)
 pcb.write_bytes(board)
 assert not any(a['severity']=='error' for a in run('common'))
 pcb.write_bytes(board.replace(b'(drill oval 0.65 1.3)',b'(drill oval 0.34 0.68)'))
 assert sum('JLC multilayer plated slot width' in a['description'] for a in run('common-width'))==4
 rules.write_bytes(saved)
 pcb.write_bytes(board)
 with (d/'lvds16.kicad_dru').open('ab') as f:f.write(b'\n'+Path('JLC-silk.kicad_dru').read_bytes().split(b'\n',1)[1])
 v=run('silk')
 assert any('JLC legend' in a['description'] or 'JLC front' in a['description'] for a in v),v[:1]
