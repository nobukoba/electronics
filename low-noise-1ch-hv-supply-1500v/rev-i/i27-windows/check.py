import argparse, csv, hashlib, json, math, os, sys, zipfile
from pathlib import Path
root=Path(__file__).resolve().parent
expected="5d5f0bc6ee2ee2cd1e355c839beb0ae0d548b4100c9c968a8507dd8d3b602341"
def check(ok,msg):
    if not ok: raise SystemExit(msg)
def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
parser=argparse.ArgumentParser()
parser.add_argument('folder',type=Path)
parser.add_argument('--extract',action='store_true')
parser.add_argument('--smoke',action='store_true')
args=parser.parse_args()
dest=args.folder.resolve()
if args.extract:
    archive=root/'HV01-I27-review.zip'
    check(digest(archive)==expected,'ZIP checksum mismatch. Download again.')
    check(not dest.exists(),'Choose a NEW work directory.')
    with zipfile.ZipFile(archive) as z: z.extractall(dest)
    print('ZIP SHA256 OK')
man=json.loads((dest/'i27/manifest.json').read_text())
check(len(man)==304,'Bad manifest')
for name,h in man.items():
    p=dest/name
    check(p.resolve().is_relative_to(dest) and p.is_file() and digest(p)==h,'Check file: '+name)
print('304 files OK')
if args.smoke:
    for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS']:os.environ[key]='1'
    import numpy, scipy, shapely, pyamg, numba
    print(sys.version,[(m.__name__,m.__version__) for m in (numpy,scipy,shapely,pyamg,numba)])
    em=dest/'i27/em'
    polys=json.loads((em/'polys.json').read_text())
    check(sum(max(x for x,y in pts)>=56 for l,k,r,pts in polys)==349,'Geometry mismatch')
    for step,ref in [(0.5,5.70777),(0.4,5.43049),(0.32,5.88806)]:
        with (em/f'field-{step}-512-4.2.csv').open() as f:
            table={r['net']:r for r in csv.DictReader(f)}
        check(abs(float(table['AC']['coupling_fF'])-ref)<0.001,'Reference mismatch')
    a=pyamg.gallery.poisson((6,6),format='csr')
    b=numpy.ones(a.shape[0])
    x=pyamg.ruge_stuben_solver(a).solve(b,tol=1e-9)
    check(numpy.linalg.norm(a@x-b)<1e-6,'AMG failed')
    check(shapely.intersects_xy(shapely.box(0,0,1,1),.5,.5),'Shapely failed')
    check(numba.njit(lambda x:x*x)(3)==9,'JIT failed')
    print('EM smoke OK (no field simulation run)')
