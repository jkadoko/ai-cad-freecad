"""Parametric FreeCAD builder for McMaster-Carr 3757N46 Spur Gear with Clamping Hub.

Translated from `data/cad-sample-1/PROMPT2.md`.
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

import Mesh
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
    "part_number": "3757N46",
    "part_name": "SpurGear_3757N46",
    "material": "303 Stainless Steel",
    "density_g_cm3": 7.99,
    "gear_module_mm": 1.0,
    "num_teeth": 35,
    "pressure_angle_deg": 20.0,
    "addendum_coeff": 1.0,
    "dedendum_coeff": 1.25,
    "root_fillet_coeff": 0.38,
    "face_width_mm": 6.0,
    "hub_width_mm": 10.0,
    "hub_od_mm": 19.0,
    "bore_dia_mm": 8.0,
    "chamfer_mm": 0.5,
    "slit_width_mm": 1.5,
    "m3_clearance_dia_mm": 3.4,
    "m3_tap_drill_dia_mm": 2.5,
    "clamp_screw_radial_y_mm": 6.5,
    "clamp_tap_bottom_z_mm": -4.5,
}

REPO_ROOT = (
    Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
)
OUTPUT_DIR = REPO_ROOT / "output" / "cad-sample-1"


def build_revolved_blank(p: dict) -> Part.Shape:
    """Step 2 & Step 7: Base 360-deg revolve around X-axis with 0.5 mm chamfers."""
    r_bore = p["bore_dia_mm"] / 2.0
    r_hub = p["hub_od_mm"] / 2.0
    pitch_dia = p["gear_module_mm"] * p["num_teeth"]
    r_gear = (pitch_dia / 2.0) + (p["addendum_coeff"] * p["gear_module_mm"])
    w_face = p["face_width_mm"]
    w_total = w_face + p["hub_width_mm"]
    c = p["chamfer_mm"]

    # Closed L-profile in XY plane (z = 0, y > 0) incorporating 0.5 mm chamfers
    # on gear OD edges (x = 0, x = w_face) and 8 mm bore entrances (x = 0, x = w_total)
    pts = [
        App.Vector(0.0, r_bore + c, 0.0),
        App.Vector(0.0, r_gear - c, 0.0),
        App.Vector(c, r_gear, 0.0),
        App.Vector(w_face - c, r_gear, 0.0),
        App.Vector(w_face, r_gear - c, 0.0),
        App.Vector(w_face, r_hub, 0.0),
        App.Vector(w_total, r_hub, 0.0),
        App.Vector(w_total, r_bore + c, 0.0),
        App.Vector(w_total - c, r_bore, 0.0),
        App.Vector(c, r_bore, 0.0),
        App.Vector(0.0, r_bore + c, 0.0),
    ]

    wire = Part.makePolygon(pts)
    face = Part.Face(wire)
    blank = face.revolve(App.Vector(0.0, 0.0, 0.0), App.Vector(1.0, 0.0, 0.0), 360.0)
    return blank


def build_involute_tooth_cutter(p: dict) -> Part.Shape:
    """Step 3 & Step 4: 35-tooth 20-deg involute void cutter across Face_Width."""
    builder = fcgear.FCWireBuilder()
    involute.CreateExternalGear(
        builder,
        p["gear_module_mm"],
        p["num_teeth"],
        p["pressure_angle_deg"],
        split=True,
        addCoeff=p["addendum_coeff"],
        dedCoeff=p["dedendum_coeff"],
        filletCoeff=p["root_fillet_coeff"],
        shiftCoeff=0.0,
    )
    gear_wire_xy = Part.Wire([seg.toShape() for seg in builder.wire])
    gear_face_xy = Part.Face(gear_wire_xy)

    # Rotate XY gear profile onto YZ plane (normal along +X) and shift slightly (-0.1 mm)
    # to eliminate coplanar boolean faces at x = 0 and x = Face_Width.
    x_pad = 0.2
    rot_to_yz = App.Rotation(App.Vector(0.0, 1.0, 0.0), 90.0)
    gear_face_yz = gear_face_xy.transformed(
        App.Placement(App.Vector(-x_pad, 0.0, 0.0), rot_to_yz).toMatrix()
    )
    extrude_len = p["face_width_mm"] + (2.0 * x_pad)
    gear_solid = gear_face_yz.extrude(App.Vector(extrude_len, 0.0, 0.0))

    pitch_dia = p["gear_module_mm"] * p["num_teeth"]
    r_outer_bound = (pitch_dia / 2.0) + (p["addendum_coeff"] * p["gear_module_mm"]) + 1.0
    bounding_cyl = Part.makeCylinder(
        r_outer_bound,
        extrude_len,
        App.Vector(-x_pad, 0.0, 0.0),
        App.Vector(1.0, 0.0, 0.0),
    )

    # Subtracting the involute gear solid from the bounding cylinder leaves the 35 tooth voids
    tooth_voids = bounding_cyl.cut(gear_solid)
    return tooth_voids


def cut_clamping_features(shape: Part.Shape, p: dict) -> Part.Shape:
    """Step 5 & Step 6: Clamping flexure slit + M3 clearance & blind tapped holes."""
    w_face = p["face_width_mm"]
    w_hub = p["hub_width_mm"]
    r_hub = p["hub_od_mm"] / 2.0
    slit_w = p["slit_width_mm"]

    # Step 5: Narrow 1.5 mm slit centered on Z = 0, extending along +Y from center past Hub OD
    slit_box = Part.makeBox(
        w_hub + 0.5,
        r_hub + 2.0,
        slit_w,
        App.Vector(w_face, 0.0, -slit_w / 2.0),
    )
    result = shape.cut(slit_box)

    # Step 6: M3 clamping screw holes at hub midpoint (x = w_face + w_hub/2)
    x_screw = w_face + (w_hub / 2.0)
    y_screw = p["clamp_screw_radial_y_mm"]

    # Step 6A: Upper jaw clearance hole (Ø 3.4 mm, z = 0 up through top of hub)
    r_clear = p["m3_clearance_dia_mm"] / 2.0
    clearance_cyl = Part.makeCylinder(
        r_clear,
        r_hub + 2.0,
        App.Vector(x_screw, y_screw, 0.0),
        App.Vector(0.0, 0.0, 1.0),
    )
    result = result.cut(clearance_cyl)

    # Step 6B: Lower jaw blind M3x0.5 tapped hole (Ø 2.5 mm tap drill, z = 0 down to z_bottom)
    r_tap = p["m3_tap_drill_dia_mm"] / 2.0
    tap_depth = abs(p["clamp_tap_bottom_z_mm"])
    tap_cyl = Part.makeCylinder(
        r_tap,
        tap_depth,
        App.Vector(x_screw, y_screw, 0.0),
        App.Vector(0.0, 0.0, -1.0),
    )
    result = result.cut(tap_cyl)
    return result


def validate_geometry(shape: Part.Shape, p: dict) -> dict:
    """Run deterministic topological and dimensional checks."""
    bbox = shape.BoundBox
    max_radial_r = max(math.hypot(v.Y, v.Z) for v in shape.Vertexes)
    circumscribed_od = 2.0 * max_radial_r
    volume_mm3 = shape.Volume
    mass_g = (volume_mm3 / 1000.0) * p["density_g_cm3"]

    target_width = p["face_width_mm"] + p["hub_width_mm"]
    target_od = (p["gear_module_mm"] * p["num_teeth"]) + (
        2.0 * p["addendum_coeff"] * p["gear_module_mm"]
    )

    checks = {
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
    checks["od_ok"] = abs(circumscribed_od - target_od) <= 0.05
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

    # Reuse or create clean document without opening transactions (per freecad-bridge rules)
    if doc_name in App.listDocuments():
        doc = App.getDocument(doc_name)
        for obj in list(doc.Objects):
            doc.removeObject(obj.Name)
    else:
        doc = App.newDocument(doc_name)
    App.setActiveDocument(doc.Name)

    # Execute feature pipeline
    blank = build_revolved_blank(PARAMS)
    tooth_cutter = build_involute_tooth_cutter(PARAMS)
    geared_body = blank.cut(tooth_cutter)
    final_shape = cut_clamping_features(geared_body, PARAMS).removeSplitter()

    # Add parametric feature object & metadata to document
    part_obj = doc.addObject("Part::Feature", PARAMS["part_name"])
    part_obj.Label = f"{PARAMS['part_name']} ({PARAMS['material']})"
    part_obj.Shape = final_shape
    doc.recompute()

    # Step 8: Physical Material appearance (303 Stainless Steel brushed metallic look)
    if App.GuiUp and Gui is not None:
        vobj = part_obj.ViewObject
        vobj.ShapeColor = (0.76, 0.78, 0.80)
        vobj.DisplayMode = "Flat Lines"
        Gui.activateWorkbench("PartWorkbench")
        view = Gui.ActiveDocument.ActiveView
        view.viewIsometric()
        view.fitAll()

    # Validate geometry
    report = validate_geometry(part_obj.Shape, PARAMS)

    # Export CAD artifacts (.FCStd, .STEP, .STL)
    fcstd_path = OUTPUT_DIR / f"{doc_name}.FCStd"
    step_path = OUTPUT_DIR / f"{doc_name}.step"
    stl_path = OUTPUT_DIR / f"{doc_name}.stl"
    report_path = OUTPUT_DIR / "validation_report.json"

    doc.saveAs(str(fcstd_path))
    Part.export([part_obj], str(step_path))
    mesh_obj = MeshPart.meshFromShape(
        Shape=part_obj.Shape, LinearDeflection=0.03, AngularDeflection=0.15, Relative=False
    )
    mesh_obj.write(str(stl_path))

    # Export viewport screenshots if GUI is active
    screenshots = []
    if App.GuiUp and Gui is not None:
        view = Gui.ActiveDocument.ActiveView
        views = {
            "iso": lambda v: v.viewIsometric(),
            "front_gear": lambda v: v.viewLeft(),
            "back_hub": lambda v: v.viewRight(),
            "top_clamp": lambda v: v.viewTop(),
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
