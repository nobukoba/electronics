"""Stage the frozen K inputs outside Git. Does not launch any solver."""
import argparse, csv, hashlib, os, runpy, zipfile
from pathlib import Path

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("target", type=Path, help="New empty project directory outside the checkout")
parser.add_argument("--ti", action="store_true", help="Fetch the two pinned TI models if missing")
parser.add_argument("--offline", action="store_true", help="Verify both cached TI files without network")
parser.add_argument("--workers", type=int, default=2, choices=range(1, 9))
args = parser.parse_args()
root = args.target.resolve()
if root.is_relative_to(here.parents[1]) or root.exists():
    parser.error("Choose a new path outside the repository")
for entry in (here / "handoff.sha256").read_text().splitlines():
    digest, name = entry.split()
    if hashlib.sha256((here / name).read_bytes()).hexdigest() != digest:
        raise SystemExit("Unexpected archive contents: " + name)
if args.ti or args.offline:
    cache = Path(os.getenv("X_MODELS") or Path.home() / "PP417-models")
    cache.mkdir(parents=True, exist_ok=True)
    ti = runpy.run_path(str(here.parent / "rev-y/spice/run_models.py"))
    for spec in ti["SPECS"][:2]:
        ti["obtain"](cache, spec, args.offline)
    print("TI cache:", cache)
root.mkdir(parents=True)
for name, sub in [("KiCad", "."), ("em", "."), ("case-step", "case"), ("spice", "spice")]:
    with zipfile.ZipFile(here / (name + ".zip")) as z:
        z.extractall(root / sub)
spice = root / "spice"
for name, count in [("replay.py", 8), ("train.py", 3)]:
    path = spice / name
    text = path.read_text(encoding="utf-8")
    old = f"ThreadPoolExecutor({count})"
    if text.count(old) != 1:
        raise ValueError("Inspect parallelism in " + name)
    path.write_text(text.replace(old, f"ThreadPoolExecutor({min(args.workers, count)})"), encoding="utf-8")
with (here / "verification.csv").open(encoding="utf-8") as f:
    expected = {r["case"] for r in csv.DictReader(f)}
if len(expected) != 168 or {p.stem for p in (spice / "decks").glob("*.cir")} != expected:
    raise ValueError("Case index mismatch")
print("Staged 168 cases. No simulations started.", root)
