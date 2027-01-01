"""Check R269-H project, courtyard coverage and DRC regressions on scratch copies."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from pp417_profile import apply


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--cli", default=os.getenv("KICAD_CLI", "kicad-cli"))
    parser.add_argument("--test", action="store_true", help="inject faults on a temporary copy")
    args = parser.parse_args()
    pro = args.project.resolve()
    apply(pro)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "candidate"
        folder.mkdir()
        for item in [pro, pro.with_suffix(".kicad_dru"), pro.with_suffix(".kicad_sch"),
                     pro.with_suffix(".kicad_pcb"), pro.parent / "fp-lib-table",
                     pro.parent / "sym-lib-table", pro.parent / "PP417.kicad_sym"]:
            shutil.copy2(item, folder)
        shutil.copytree(pro.parent / "PP417.pretty", folder / "PP417.pretty")
        pcb = folder / pro.with_suffix(".kicad_pcb").name
        local = folder / pro.name
        report = folder / "drc.json"

        def check(*cmd):
            subprocess.run([args.cli, *cmd], cwd=folder, check=True, stdout=subprocess.DEVNULL)

        def drc():
            check("pcb", "drc", "--refill-zones", "--schematic-parity", "--format",
                  "json", "-o", report.name, pcb.name)
            result = json.loads(report.read_text(encoding="utf-8-sig"))
            for key in ("unconnected_items", "schematic_parity"):
                if result[key]:
                    raise RuntimeError(result[key])
            return result["violations"]

        check("sch", "erc", "--exit-code-violations", "-o", "erc.rpt",
              pcb.with_suffix(".kicad_sch").name)
        issues = drc()
        if issues:
            raise RuntimeError(issues)
        print("ERC, DRC, connectivity and schematic parity OK")
        data = json.loads(local.read_text(encoding="utf-8"))
        data["board"]["design_settings"]["rule_severities"]["missing_courtyard"] = "warning"
        local.write_text(json.dumps(data), encoding="utf-8")
        allowed = {f"H{i}" for i in range(1, 5)} | {f"TP{i}" for i in range(1, 13)}
        for issue in drc():
            refs = {i["description"].split()[-1] for i in issue["items"]}
            if issue["type"] != "missing_courtyard" or not refs or not refs <= allowed:
                raise RuntimeError(issue)
        print("Courtyard audit OK (exceptions H1-H4, TP1-TP12 only)")
        if not args.test:
            return
        shutil.copy2(pro, local)
        text = pcb.read_text(encoding="utf-8")
        before, on = text.split('(gr_text "ON"', 1)
        bad = before + '(gr_text "ON"' + on.replace("(thickness 0.16)", "(thickness 0.10)", 1)
        bad = bad.replace("(drill 0.84)", "(drill oval 0.4 1.12)", 1)
        bad = bad.replace("(drill 0.9)", "(drill oval 0.6 0.9)", 1)
        bad = bad.replace("(at 3.47 1.27 180)", "(at 3.47 -0.1 180)", 1)
        pcb.write_text(bad.replace("(solder_mask_margin 0.01)", "(solder_mask_margin 0)", 1),
                       encoding="utf-8")
        # Raise the spacing limit in the disposable copy to exercise the pad-pair selector.
        rules = local.with_suffix(".kicad_dru")
        rules.write_text(rules.read_text(encoding="utf-8").replace("(min 3mm)", "(min 4mm)"),
                         encoding="utf-8")
        failures = [v for v in drc() if v["severity"] == "error"]
        detected = {v["type"] for v in failures}
        expected = {"assertion_failure", "text_thickness", "clearance",
                    "annular_width", "hole_to_hole", "drill_out_of_range"}
        missing = expected - detected
        for rule in ("plated slot", "nonplated slot", "PTH pad to SMD",
                     "round pad mask", "component hole spacing", "plated component pad"):
            if not any("PP417 " + rule in v["description"] for v in failures):
                missing.add(rule)
        if missing:
            raise RuntimeError(f"Regression check did not catch {missing}, got {detected}")
        print("Mask, silk, holes, slots, annular ring and PTH/SMD regression checks OK")


if __name__ == "__main__":
    main()
