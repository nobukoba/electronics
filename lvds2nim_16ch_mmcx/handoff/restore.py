"""Offline restore. Python 3.9+; refuses to overwrite an existing workspace."""
from pathlib import Path
import sys, hashlib, zipfile
here = Path(__file__).resolve().parent
if "--legacy" not in sys.argv:
    import subprocess
    dest = Path(sys.argv[1] if len(sys.argv)>1 else "LVDS16-work").resolve()
    archive = here/"TrialL-39mm-review.zip"
    digest = "c371633fe2922619a279b10632c9b3312850c5359d6847869971b35358f38b9b"
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=digest:
        sys.exit("SHA-256 mismatch: "+archive.name)
    with zipfile.ZipFile(archive) as z:
        if z.testzip():
            sys.exit("CRC mismatch")
        for name in ("lvds16.kicad_pcb","lvds16.kicad_pro","lvds16.kicad_sch","lvds16.kicad_dru","debug/diagnose.py","debug/plan.json","stack-16mm.step"):
            z.getinfo("trial-L/"+name)
        dest.mkdir(parents=True,exist_ok=False)
        z.extractall(dest)
    folder=dest/"trial-L"
    subprocess.run([sys.executable,"-X","utf8","debug/diagnose.py","--self-test"],cwd=folder,check=True)
    print("Open",folder/"lvds16.kicad_pro")
    sys.exit(0)
sys.argv.remove("--legacy")
files = {
    'StockH-R10-review.zip': ('stock-H', '207b0dea10ce31260aec47575704e3dd167289ece278f4b3d1aec23d696b4e1c'),
    'StockG-baseline.zip': ('stock-G', '86bce56e393d7df384f653fbfd29409aaf8b377ea361fb12716e1632dd0d47ca'),
}
dest = Path(sys.argv[1] if len(sys.argv)>1 else 'LVDS16-work').resolve()
for name, (folder, digest) in files.items():
    path = here/name
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        sys.exit('SHA-256 mismatch: '+name)
    with zipfile.ZipFile(path) as z:
        if z.testzip():
            sys.exit('CRC mismatch: '+name)
        for item in ['lvds16.kicad_'+x for x in ['pcb','sch','pro','dru']]+['CPL-'+folder[-1]+'.csv','after.xml']:
            z.getinfo(item)
        print('Verified', name, len(z.namelist()))
dest.mkdir(parents=True, exist_ok=False)
for name, (folder, _) in files.items():
    with zipfile.ZipFile(here/name) as z:
        z.extractall(dest/folder)
print('Open', dest/'stock-H/lvds16.kicad_pro')
