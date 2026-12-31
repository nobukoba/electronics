"""Rebuild all revisions in isolation and compare against the checked-out CAD."""
from pathlib import Path
import argparse
import ctypes
import json
import os
import runpy
import shutil
import struct
import sys
import sysconfig
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def windows_runtime(work):
    if sys.platform != "win32":
        return None
    try:
        return ctypes.WinDLL("msvcp140.dll")
    except OSError:
        # Reuse the runtime bundled in the pinned NumPy wheel for this process.
        libs = Path(sysconfig.get_path("platlib")) / "numpy.libs"
        dll, = libs.glob("msvcp140-*.dll")
        target = work / "msvcp140.dll"
        shutil.copyfile(dll, target)
        return ctypes.WinDLL(str(target))


def geometry(path):
    import cadquery as cq
    shape = cq.importers.importStep(str(path)).val()
    require(shape.isValid(), f"Invalid STEP: {path}")

    def signature(item):
        b = item.BoundingBox()
        return tuple(round(v, 4) for v in (
            item.Area(), *item.Center().toTuple(),
            b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax))

    return sorted((round(s.Volume(), 3), signature(s),
                   sorted(signature(f) for f in s.Faces())) for s in shape.Solids())


def mesh(path):
    data = path.read_bytes()
    n, = struct.unpack_from("<I", data, 80)
    require(0 < n and len(data) == 84 + 50*n, f"Invalid STL: {path}")
    coords = [[], [], []]
    for tri in struct.iter_unpack("<12fH", data[84:]):
        for i in range(3):
            coords[i].extend(tri[3+i:12:3])
    return n, [(round(min(c), 3), round(max(c), 3)) for c in coords]


def check_zip(folder, names, archive_name):
    with zipfile.ZipFile(folder / archive_name) as archive:
        require(sorted(archive.namelist()) == sorted(names), "RFQ member list")
        for name in names:
            a, b = archive.read(name), (folder / name).read_bytes()
            require(a.replace(b"\r\n", b"\n") == b.replace(b"\r\n", b"\n"),
                    f"RFQ content differs: {folder / name}")


def rebuild(work, revision, source, scripts, inputs, steps, stls):
    out = work / revision
    out.mkdir()
    for name in scripts + inputs:
        shutil.copyfile(source / name, out / name)
    for name in scripts:
        runpy.run_path(str(out / name), run_name="__main__")
    report = "validation.json"
    require(json.loads((source / report).read_bytes()) == json.loads((out / report).read_bytes()),
            f"{revision} validation.json differs")
    for name in steps:
        require(geometry(source / name) == geometry(out / name), f"STEP differs: {name}")
    for name in stls:
        require(mesh(source / name) == mesh(out / name), f"STL count or bounds differ: {name}")
    if inputs:
        for folder in (source, out):
            archive_name = {'R1-B':'R1_RFQ.zip','R1-C':'R1C_RFQ.zip','R1-D':'R1D_RFQ.zip','R1-E':'R1E_RFQ.zip','R1-F':'R1F_RFQ.zip','R1-H':'R1H_RFQ.zip','R1-G':'R1G_RFQ.zip'}[revision]
            quoted = [name for name in steps if not name.endswith('_fit.step') and name != '05_bar.step']
            check_zip(folder, quoted + inputs + [report], archive_name)
    print(f"PASS {revision}: validation, {len(steps)} STEP, {len(stls)} STL"
          + (", RFQ ZIP" if inputs else ""), flush=True)


if __name__ == "__main__":
    require(__debug__, "Run without -O or PYTHONOPTIMIZE to enable CAD checks")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New directory, must not exist")
    args = parser.parse_args()
    work = args.out.resolve() if args.out else Path(tempfile.mkdtemp(prefix="nim-cad-"))
    if args.out:
        work.mkdir(parents=True, exist_ok=False)
    print(f"Output: {work}", flush=True)
    runtime = windows_runtime(work)
    rebuild(work, "R1-H", ROOT / "rev-r1h", ["build.py"],
            ["RFQ.txt", "BOM.csv"],
            ["01_frame.step", "02_cover.step", "03_front.step", "04_rear.step",
             "R1H.step", "R1H_fit.step"], ["assembled.stl", "insertion.stl", "exploded.stl"])
    for part in ("02_cover.step", "03_front.step", "04_rear.step"):
        require(geometry(work/"R1-H"/part) == geometry(ROOT/"rev-r1g"/part),
                f"R1-H must retain R1-G cover and panels: {part}")
    rebuild(work, "R1-G", ROOT / "rev-r1g", ["build.py"],
            ["RFQ.txt", "BOM.csv"],
            ["01_frame.step", "02_cover.step", "03_front.step", "04_rear.step",
             "R1G.step", "R1G_fit.step"], ["assembled.stl", "insertion.stl", "exploded.stl"])
    for part in ("02_cover.step", "03_front.step", "04_rear.step"):
        require(geometry(work/"R1-G"/part) == geometry(ROOT/"rev-r1f"/part),
                f"R1-G must retain R1-F cover and panels: {part}")
    rebuild(work, "R1-F", ROOT / "rev-r1f", ["build.py"],
            ["RFQ.txt", "BOM.csv"],
            ["01_frame.step", "02_cover.step", "03_front.step", "04_rear.step",
             "R1F.step", "R1F_fit.step"], ["assembled.stl", "insertion.stl", "exploded.stl"])
    for panel in ("03_front.step", "04_rear.step"):
        require(geometry(work/"R1-F"/panel) == geometry(ROOT/"rev-r1e"/panel),
                f"R1-F must retain the R1-E flat panel: {panel}")
    rebuild(work, "R1-E", ROOT / "rev-r1e", ["build.py"],
            ["RFQ.txt", "BOM.csv"],
            ["01_frame.step", "02_cover.step", "03_front.step", "04_rear.step", "05_angle.step",
             "R1E.step", "R1E_fit.step"], ["assembled.stl", "insertion.stl", "exploded.stl"])
    require(geometry(work/"R1-E/03_front.step") == geometry(ROOT/"rev-r1d/03_front.step"),
            "R1-E front must retain the R1-D flat panel")
    rebuild(work, "R1-D", ROOT / "rev-r1d", ["build.py"],
            ["RFQ.txt", "BOM.csv"],
            ["01_frame.step", "02_cover.step", "03_front.step", "04_rear.step", "05_bar.step",
             "R1D.step", "R1D_fit.step"], ["assembled.stl", "insertion.stl", "exploded.stl"])
    rebuild(work, "R1-C", ROOT / "rev-r1c", ["build.py"],
            ["RFQ.txt", "BOM.csv"],
            ["01_frame.step", "02_cover.step", "03_front.step", "04_rear.step", "R1C.step", "R1C_fit.step"],
            ["assembled.stl", "insertion.stl", "exploded.stl"])
    rebuild(work, "R1-B", ROOT / "rev-r1", ["build.py"],
            ["RFQ.txt", "BOM.csv", "sections.svg"],
            ["01_frame.step", "02_cover.step", "03_front.step", "04_rear.step", "R1.step"],
            ["assembled.stl", "insertion.stl", "exploded.stl"])
    rebuild(work, "R0", ROOT, ["generate_nim.py", "export_stl.py"], [],
            ["01_main_frame.step", "02_side_cover.step", "03_front_panel.step",
             "04_rear_panel.step", "NIM_1W_R0_assembly.step"],
            ["NIM_1W_R0_assembled.stl", "NIM_1W_R0_exploded.stl"])

    # Check the released CAD inputs before comparing the separate drawing set.
    import subprocess
    for revision, count in [('rev-r1h', 6), ('rev-r1g', 6), ('rev-r1f', 6), ('rev-r1e', 6), ('rev-r1d', 6), ('rev-r1c', 6), ('rev-r1', 5)]:
        drawings = work / (revision + '-drawings')
        subprocess.run([sys.executable, ROOT/revision/'draw.py', '--out', drawings], check=True)
        require(len(list(drawings.glob('*.svg'))) == count, 'SVG count')
        for generated in drawings.iterdir():
            saved = ROOT/revision/'drawings'/generated.name
            if generated.suffix == '.svg':
                require(saved.read_text(encoding='utf8') == generated.read_text(encoding='utf8'),
                        f'SVG differs: {saved}')
            else:
                require(saved.read_bytes() == generated.read_bytes(), f'PDF differs: {saved}')
        print(f'PASS drawing comparison: {count} SVG and A3 PDF')
