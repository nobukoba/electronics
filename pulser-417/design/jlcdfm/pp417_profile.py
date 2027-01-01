"""Install or audit the PP417 R269-H KiCad 10 settings. No board edits."""
import argparse
import json
from pathlib import Path
import shutil

TEMPLATE = Path(__file__).with_name("pulser-417.kicad_dru")
MINIMUM = {
    "rules": {
        "min_clearance": 0.18, "min_track_width": 0.18,
        "min_hole_clearance": 0.25, "min_copper_edge_clearance": 0.25,
        "min_hole_to_hole": 0.20, "min_via_annular_width": 0.10,
        "min_via_diameter": 0.55, "min_through_hole_diameter": 0.30,
        "min_silk_clearance": 0.15, "min_text_height": 1.0,
        "min_text_thickness": 0.15,
    },
    "defaults": {
        "silk_line_width": 0.15, "silk_text_thickness": 0.15,
        "silk_text_size_h": 1.0, "silk_text_size_v": 1.0,
    },
}
ERRORS = """clearance hole_clearance hole_to_hole copper_edge_clearance
track_width annular_width solder_mask_bridge silk_edge_clearance
silk_over_copper silk_overlap text_height text_thickness""".split()


def apply(project, write=False):
    if project.suffix != ".kicad_pro" or not project.with_suffix(".kicad_pcb").is_file():
        raise ValueError("Expected a KiCad project and matching PCB")
    rules = project.with_suffix(".kicad_dru")
    template = TEMPLATE.read_text(encoding="utf-8-sig").strip()
    if rules.exists() and rules.read_text(encoding="utf-8-sig").strip() != template:
        raise ValueError(f"Review manually, existing rules differ: {rules}")
    data = json.loads(project.read_text(encoding="utf-8-sig"))
    d = data["board"]["design_settings"]
    if d.get("drc_exclusions"):
        raise ValueError("Review existing DRC exclusions manually")
    changes = []
    for group, targets in MINIMUM.items():
        for name, minimum in targets.items():
            if d[group][name] < minimum:
                d[group][name] = minimum
                changes.append(name)
    for key in ERRORS:
        if d["rule_severities"][key] != "error":
            d["rule_severities"][key] = "error"
            changes.append(key)
    if write:
        if changes:
            backup = project.with_suffix(".kicad_pro.before-dfm")
            if backup.exists():
                raise FileExistsError(backup)
            shutil.copyfile(project, backup)
            project.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if not rules.exists():
            rules.write_text(template + "\n", encoding="utf-8")
    elif changes or not rules.exists():
        raise ValueError(f"Settings differ: {changes}, rules present: {rules.exists()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    apply(args.project, args.apply)
    print("Settings OK. Run KiCad DRC and inspect the final Gerbers separately.")
