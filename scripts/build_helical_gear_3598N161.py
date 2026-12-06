"""Parametric FreeCAD builder for McMaster-Carr 3598N161 Right-Hand Helical Gear with Hub.

Translated from `data/cad-sample-2/PROMPT.md` and `High-Power-Metal-Gear,-Parallel,.md`.
Prioritizes explicit transverse Pitch Diameter = 20.0 mm and Right-Hand 21.5-deg helix.
Compatible with both `freecad-bridge` MCP (live FreeCAD GUI) and `FreeCADCmd` CLI.
"""

import json
import math
import os
import sys
from pathlib import Path

# Access pre-bound FreeCAD / FreeCADGui in freecad-bridge, or fall back in CLI mode
App = globals().get("App") or sys.modules.get("FreeCAD") or __import__("FreeCAD")
Gui = globals().get("Gui") or sys.modules.get("FreeCADGui")

import MeshPart
import Part

# Ensure FreeCAD's built-in PartDesign fcgear module is importable
_pd_path = os.path.join(App.getHomePath(), "Mod", "PartDesign")
if _pd_path not in sys.path and os.path.isdir(_pd_path):
    sys.path.append(_pd_path)

from fcgear import fcgear, involute  # noqa: E402


# ==============================================================================
# 1. User Parameters (Parametric Design Intent)
# ==============================================================================
PARAMS = {
    "part_number": "3598N161",
    "part_name": "HelicalGear_3598N161",
    "material": "4140 Alloy Steel (Hardened)",
    "density_g_cm3": 7.85,
    "gear_module_mm": 1.0,
    "num_teeth": 20,
    "pressure_angle_deg": 20.0,
    "helix_angle_deg": 21.5,
    "hand": "RH",
    "pitch_dia_mm": 20.0,
    "outer_dia_mm": 22.0,
    "addendum_coeff": 1.0,
    "dedendum_coeff": 1.25,
    "root_fillet_coeff": 0.38,
    "face_width_mm": 8.0,
    "hub_dia_mm": 17.0,
    "hub_width_mm": 10.0,
    "bore_dia_mm": 6.0,
    "chamfer_mm": 0.3,
    "loft_sections": 11,
}

REPO_ROOT = (
    Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
)
OUTPUT_DIR = REPO_ROOT / "output" / "cad-sample-2"


def compute_helical_lead_mm(p: dict) -> float:
    """Axial lead L = (pi * Pitch_Dia) / tan(helix_angle) at explicit 20 mm pitch circle."""
    beta_rad = math.radians(p["helix_angle_deg"])
    return (math.pi * p["pitch_dia_mm"]) / math.tan(beta_rad)


def build_stepped_blank(p: dict) -> Part.Shape:
    """Steps 1-3: Ø22 mm blank + Ø6 mm through-bore + Ø17 mm x 10 mm hub shoulder."""
    r_bore = p["bore_dia_mm"] / 2.0
    r_hub = p["hub_dia_mm"] / 2.0
    r_gear = p["outer_dia_mm"] / 2.0
    w_face = p["face_width_mm"]
    w_total = w_face + p["hub_width_mm"]
    c = p["chamfer_mm"]

    # Closed stepped profile in XY plane (z = 0, y > 0) revolved 360 deg around X-axis
    pts = [
        App.Vector(0.0, r_bore + c, 0.0),
        App.Vector(0.0, r_gear - c, 0.0),
        App.Vector(c, r_gear, 0.0),
        App.Vector(w_face - c, r_gear, 0.0),
        App.Vector(w_face, r_gear - c, 0.0),
        App.Vector(w_face, r_hub, 0.0),
        App.Vector(w_total - c, r_hub, 0.0),
        App.Vector(w_total, r_hub - c, 0.0),
        App.Vector(w_total, r_bore + c, 0.0),
        App.Vector(w_total - c, r_bore, 0.0),
        App.Vector(c, r_bore, 0.0),
        App.Vector(0.0, r_bore + c, 0.0),
    ]
    wire = Part.makePolygon(pts)
    face = Part.Face(wire)
    return face.revolve(App.Vector(0.0, 0.0, 0.0), App.Vector(1.0, 0.0, 0.0), 360.0)


def build_helical_tooth_cutter(p: dict) -> tuple[Part.Shape, float, float]:
    """Step 4: 20-tooth 21.5-deg Right-Hand helical tooth space cutter across 8 mm face."""
    # Transverse module derived from explicit Pitch_Dia / Num_Teeth (20.0 / 20 = 1.0 mm)
    transverse_module = p["pitch_dia_mm"] / float(p["num_teeth"])

    builder = fcgear.FCWireBuilder()
    involute.CreateExternalGear(
        builder,
        transverse_module,
        p["num_teeth"],
        p["pressure_angle_deg"],
        split=True,
        addCoeff=p["addendum_coeff"],
        dedCoeff=p["dedendum_coeff"],
        filletCoeff=p["root_fillet_coeff"],
        shiftCoeff=0.0,
    )
    gear_wire_xy = Part.Wire([seg.toShape() for seg in builder.wire])

    # Place base wire onto YZ plane (x = 0, normal along +X)
    rot_to_yz = App.Rotation(App.Vector(0.0, 1.0, 0.0), 90.0)
    gear_wire_yz = gear_wire_xy.transformed(
        App.Placement(App.Vector(0.0, 0.0, 0.0), rot_to_yz).toMatrix()
    )

    lead_mm = compute_helical_lead_mm(p)
    hand_sign = 1.0 if p["hand"].upper() in ("RH", "RIGHT", "RIGHT-HAND") else -1.0
    face_twist_deg = hand_sign * 360.0 * (p["face_width_mm"] / lead_mm)

    # Extend cutter slightly past x = 0 and x = Face_Width (Root_Dia = 17.5 mm > Hub_Dia = 17.0 mm,
    # so x = 8.0..8.2 stays completely clear of the 17.0 mm hub shoulder!)
    x_pad = 0.2
    x_start = -x_pad
    x_end = p["face_width_mm"] + x_pad
    n_sec = max(5, int(p["loft_sections"]))

    section_wires = []
    for i in range(n_sec):
        t = i / float(n_sec - 1)
        x_pos = x_start + t * (x_end - x_start)
        twist_deg = hand_sign * 360.0 * (x_pos / lead_mm)
        placement = App.Placement(
            App.Vector(x_pos, 0.0, 0.0),
            App.Rotation(App.Vector(1.0, 0.0, 0.0), twist_deg),
        )
        section_wires.append(gear_wire_yz.transformed(placement.toMatrix()))

    helical_gear_solid = Part.makeLoft(section_wires, True, False, False)

    r_outer_bound = (p["outer_dia_mm"] / 2.0) + 1.0
    bounding_cyl = Part.makeCylinder(
        r_outer_bound,
        x_end - x_start,
        App.Vector(x_start, 0.0, 0.0),
        App.Vector(1.0, 0.0, 0.0),
    )
    tooth_voids = bounding_cyl.cut(helical_gear_solid)
    return tooth_voids, lead_mm, face_twist_deg


def validate_geometry(
    shape: Part.Shape, p: dict, lead_mm: float, face_twist_deg: float
) -> dict:
    """Run deterministic topological and dimensional validation."""
    bbox = shape.BoundBox
    max_radial_r = max(math.hypot(v.Y, v.Z) for v in shape.Vertexes)
    circumscribed_od = 2.0 * max_radial_r
    volume_mm3 = shape.Volume
    mass_g = (volume_mm3 / 1000.0) * p["density_g_cm3"]

    target_width = p["face_width_mm"] + p["hub_width_mm"]
    target_od = p["outer_dia_mm"]

    checks = {
        "part_number": p["part_number"],
        "hand": p["hand"],
        "helix_angle_deg": p["helix_angle_deg"],
        "helical_lead_mm": round(lead_mm, 4),
        "face_twist_deg": round(face_twist_deg, 4),
        "is_valid": bool(shape.isValid()),
        "num_solids": len(shape.Solids),
        "volume_mm3": round(volume_mm3, 2),
        "estimated_mass_g": round(mass_g, 2),
        "bbox_x_mm": round(bbox.XLength, 4),
        "bbox_y_mm": round(bbox.YLength, 4),
        "bbox_z_mm": round(bbox.ZLength, 4),
        "circumscribed_od_mm": round(circumscribed_od, 4),
        "target_overall_width_mm": target_width,
        "target_od_mm": target_od,
    }
    checks["width_ok"] = abs(bbox.XLength - target_width) <= 0.05
    checks["od_ok"] = (
        abs(bbox.YLength - target_od) <= 0.1
        and abs(bbox.ZLength - target_od) <= 0.1
        and abs(circumscribed_od - target_od) <= 0.05
    )
    checks["single_solid_ok"] = checks["num_solids"] == 1
    checks["all_passed"] = (
        checks["is_valid"]
        and checks["single_solid_ok"]
        and checks["width_ok"]
        and checks["od_ok"]
    )
    return checks


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    doc_name = PARAMS["part_name"]

    if doc_name in App.listDocuments():
        doc = App.getDocument(doc_name)
        for obj in list(doc.Objects):
            doc.removeObject(obj.Name)
    else:
        doc = App.newDocument(doc_name)
    App.setActiveDocument(doc.Name)

    # Execute feature pipeline
    blank = build_stepped_blank(PARAMS)
    tooth_cutter, lead_mm, face_twist_deg = build_helical_tooth_cutter(PARAMS)
    final_shape = blank.cut(tooth_cutter).removeSplitter()

    part_obj = doc.addObject("Part::Feature", PARAMS["part_name"])
    part_obj.Label = f"{PARAMS['part_name']} ({PARAMS['material']})"
    part_obj.Shape = final_shape
    doc.recompute()

    # Step 5: Hardened 4140 Alloy Steel finish appearance
    if App.GuiUp and Gui is not None:
        vobj = part_obj.ViewObject
        vobj.ShapeColor = (0.30, 0.32, 0.35)
        vobj.DisplayMode = "Flat Lines"
        Gui.activateWorkbench("PartWorkbench")
        view = Gui.ActiveDocument.ActiveView
        view.viewIsometric()
        view.fitAll()

    report = validate_geometry(part_obj.Shape, PARAMS, lead_mm, face_twist_deg)

    # Export CAD artifacts (.FCStd, .STEP, .STL)
    fcstd_path = OUTPUT_DIR / f"{doc_name}.FCStd"
    step_path = OUTPUT_DIR / f"{doc_name}.step"
    stl_path = OUTPUT_DIR / f"{doc_name}.stl"
    report_path = OUTPUT_DIR / "validation_report.json"

    doc.saveAs(str(fcstd_path))
    Part.export([part_obj], str(step_path))
    mesh_obj = MeshPart.meshFromShape(
        Shape=part_obj.Shape, LinearDeflection=0.02, AngularDeflection=0.12, Relative=False
    )
    mesh_obj.write(str(stl_path))

    screenshots = []
    if App.GuiUp and Gui is not None:
        view = Gui.ActiveDocument.ActiveView
        views = {
            "iso": lambda v: v.viewIsometric(),
            "front_gear": lambda v: v.viewLeft(),
            "back_hub": lambda v: v.viewRight(),
            "top_helix": lambda v: v.viewTop(),
        }
        for tag, orient_fn in views.items():
            orient_fn(view)
            view.fitAll()
            img_path = OUTPUT_DIR / f"{doc_name}_{tag}.png"
            view.saveImage(str(img_path), 1200, 900, "White")
            screenshots.append(str(img_path))
        view.viewIsometric()
        view.fitAll()

    def _rel(p: Path) -> str:
        try:
            return p.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
        except ValueError:
            return p.name

    report["exports"] = {
        "fcstd": _rel(fcstd_path),
        "step": _rel(step_path),
        "stl": _rel(stl_path),
        "screenshots": [_rel(Path(s)) for s in screenshots],
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__" or "App" in globals():
    main()
