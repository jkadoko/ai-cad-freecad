"""Parametric FreeCAD builder (v2 OEM F-Loc) for McMaster-Carr 3757N46 / KHK SUSF1-35.

Refines `v1` (`PROMPT2.md` baseline) with physical KHK `SUSF1-35` F-Loc clamping mechanics:
1. Transverse circumferential flexure relief slot behind the gear web (creates true C-clamp collar).
2. Precision 0.8 mm radial compression slit through the overhanging clamping collar.
3. Exact KHK M3 screw coordinates (K = 6.0 mm radial offset, J = 4.5 mm from hub end)
   with sub-flush Ø 6.0 mm socket-head cap screw counterbore, Ø 3.4 mm clearance hole,
   and blind Ø 2.5 mm M3x0.5 tapped hole.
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
# 1. User Parameters (OEM KHK SUSF1-35 F-Loc Design Intent)
# ==============================================================================
PARAMS = {
    "part_number": "3757N46 (KHK SUSF1-35)",
    "part_name": "SpurGear_3757N46_v2_FLoc",
    "material": "303 Stainless Steel",
    "density_g_cm3": 7.99,
    "catalog_weight_g": 60.3,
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
    "hub_back_chamfer_mm": 0.3,
    # KHK F-Loc hub parameters
    "relief_offset_from_web_mm": 0.5,
    "relief_slot_width_mm": 1.0,
    "hinge_bridge_y_limit_mm": -5.5,
    "radial_slit_width_mm": 0.8,
    "screw_offset_from_hub_end_j_mm": 4.5,
    "screw_radial_offset_k_mm": 6.0,
    "m3_counterbore_dia_mm": 6.0,
    "m3_counterbore_seat_z_mm": 3.4,
    "m3_clearance_dia_mm": 3.4,
    "m3_tap_drill_dia_mm": 2.5,
    "m3_tap_bottom_z_mm": -5.5,
}

REPO_ROOT = (
    Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
)
OUTPUT_DIR = REPO_ROOT / "output" / "cad-sample-1-v2-floc"


def build_revolved_blank(p: dict) -> Part.Shape:
    """Base 360-deg revolve around X-axis with gear OD, hub back, and bore chamfers."""
    r_bore = p["bore_dia_mm"] / 2.0
    r_hub = p["hub_od_mm"] / 2.0
    pitch_dia = p["gear_module_mm"] * p["num_teeth"]
    r_gear = (pitch_dia / 2.0) + (p["addendum_coeff"] * p["gear_module_mm"])
    w_face = p["face_width_mm"]
    w_total = w_face + p["hub_width_mm"]
    c = p["chamfer_mm"]
    ch = p["hub_back_chamfer_mm"]

    pts = [
        App.Vector(0.0, r_bore + c, 0.0),
        App.Vector(0.0, r_gear - c, 0.0),
        App.Vector(c, r_gear, 0.0),
        App.Vector(w_face - c, r_gear, 0.0),
        App.Vector(w_face, r_gear - c, 0.0),
        App.Vector(w_face, r_hub, 0.0),
        App.Vector(w_total - ch, r_hub, 0.0),
        App.Vector(w_total, r_hub - ch, 0.0),
        App.Vector(w_total, r_bore + c, 0.0),
        App.Vector(w_total - c, r_bore, 0.0),
        App.Vector(c, r_bore, 0.0),
        App.Vector(0.0, r_bore + c, 0.0),
    ]
    wire = Part.makePolygon(pts)
    face = Part.Face(wire)
    return face.revolve(App.Vector(0.0, 0.0, 0.0), App.Vector(1.0, 0.0, 0.0), 360.0)


def build_involute_tooth_cutter(p: dict) -> Part.Shape:
    """35-tooth 20-deg involute void cutter across Face_Width."""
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
    return bounding_cyl.cut(gear_solid)


def cut_floc_clamping_features(shape: Part.Shape, p: dict) -> Part.Shape:
    """Cut KHK F-Loc circumferential relief slot, radial slit, and M3 counterbore/holes."""
    w_face = p["face_width_mm"]
    w_total = w_face + p["hub_width_mm"]
    r_hub = p["hub_od_mm"] / 2.0

    # 1. Circumferential flexure relief slot (transverse saw kerf at x = 6.5..7.5 mm)
    # Leaves a 4.0 mm C-clamp hinge bridge on -Y (y in [-9.5, -5.5]) so collar flexes cleanly.
    x_relief_start = w_face + p["relief_offset_from_web_mm"]
    w_relief = p["relief_slot_width_mm"]
    y_bridge = p["hinge_bridge_y_limit_mm"]
    relief_box = Part.makeBox(
        w_relief,
        (r_hub + 2.0) - y_bridge,
        2.0 * (r_hub + 2.0),
        App.Vector(x_relief_start, y_bridge, -(r_hub + 2.0)),
    )
    result = shape.cut(relief_box)

    # 2. Radial compression slit (0.8 mm wide) from inside the relief slot through x = w_total
    slit_w = p["radial_slit_width_mm"]
    slit_start_x = x_relief_start + (0.5 * w_relief)
    slit_box = Part.makeBox(
        (w_total + 0.5) - slit_start_x,
        r_hub + 2.0,
        slit_w,
        App.Vector(slit_start_x, 0.0, -slit_w / 2.0),
    )
    result = result.cut(slit_box)

    # 3. KHK M3 clamping screw features (x = w_total - J = 11.5 mm, y = K = 6.0 mm)
    x_screw = w_total - p["screw_offset_from_hub_end_j_mm"]
    y_screw = p["screw_radial_offset_k_mm"]

    # 3A. Upper jaw coaxial Ø 3.4 mm clearance hole + Ø 6.0 mm flat-bottomed SHCS counterbore
    r_clear = p["m3_clearance_dia_mm"] / 2.0
    r_cb = p["m3_counterbore_dia_mm"] / 2.0
    z_seat = p["m3_counterbore_seat_z_mm"]

    clearance_cyl = Part.makeCylinder(
        r_clear,
        z_seat + 0.5,
        App.Vector(x_screw, y_screw, 0.0),
        App.Vector(0.0, 0.0, 1.0),
    )
    counterbore_cyl = Part.makeCylinder(
        r_cb,
        (r_hub + 2.0) - z_seat,
        App.Vector(x_screw, y_screw, z_seat),
        App.Vector(0.0, 0.0, 1.0),
    )
    upper_bolt_cutter = clearance_cyl.fuse(counterbore_cyl)
    result = result.cut(upper_bolt_cutter)

    # 3B. Lower jaw blind M3x0.5 tap-drill hole (Ø 2.5 mm)
    r_tap = p["m3_tap_drill_dia_mm"] / 2.0
    tap_depth = abs(p["m3_tap_bottom_z_mm"])
    tap_cyl = Part.makeCylinder(
        r_tap,
        tap_depth,
        App.Vector(x_screw, y_screw, 0.0),
        App.Vector(0.0, 0.0, -1.0),
    )
    result = result.cut(tap_cyl)
    return result


def validate_geometry(shape: Part.Shape, p: dict) -> dict:
    """Run deterministic topological, dimensional, and catalog mass checks."""
    bbox = shape.BoundBox
    max_radial_r = max(math.hypot(v.Y, v.Z) for v in shape.Vertexes)
    circumscribed_od = 2.0 * max_radial_r
    volume_mm3 = shape.Volume
    mass_g = (volume_mm3 / 1000.0) * p["density_g_cm3"]
    mass_diff_pct = ((mass_g - p["catalog_weight_g"]) / p["catalog_weight_g"]) * 100.0

    target_width = p["face_width_mm"] + p["hub_width_mm"]
    target_od = (p["gear_module_mm"] * p["num_teeth"]) + (
        2.0 * p["addendum_coeff"] * p["gear_module_mm"]
    )

    checks = {
        "part_number": p["part_number"],
        "variant": "v2_oem_floc",
        "is_valid": bool(shape.isValid()),
        "num_solids": len(shape.Solids),
        "volume_mm3": round(volume_mm3, 2),
        "estimated_mass_g": round(mass_g, 2),
        "catalog_weight_g": p["catalog_weight_g"],
        "mass_delta_pct": round(mass_diff_pct, 2),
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

    if doc_name in App.listDocuments():
        doc = App.getDocument(doc_name)
        for obj in list(doc.Objects):
            doc.removeObject(obj.Name)
    else:
        doc = App.newDocument(doc_name)
    App.setActiveDocument(doc.Name)

    blank = build_revolved_blank(PARAMS)
    tooth_cutter = build_involute_tooth_cutter(PARAMS)
    geared_body = blank.cut(tooth_cutter)
    final_shape = cut_floc_clamping_features(geared_body, PARAMS).removeSplitter()

    part_obj = doc.addObject("Part::Feature", PARAMS["part_name"])
    part_obj.Label = f"{PARAMS['part_name']} ({PARAMS['material']})"
    part_obj.Shape = final_shape
    doc.recompute()

    if App.GuiUp and Gui is not None:
        vobj = part_obj.ViewObject
        vobj.ShapeColor = (0.76, 0.78, 0.80)
        vobj.DisplayMode = "Flat Lines"
        Gui.activateWorkbench("PartWorkbench")
        view = Gui.ActiveDocument.ActiveView
        view.viewIsometric()
        view.fitAll()

    report = validate_geometry(part_obj.Shape, PARAMS)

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

    report["exports"] = {
        "fcstd": str(fcstd_path),
        "step": str(step_path),
        "stl": str(stl_path),
        "screenshots": screenshots,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__" or "App" in globals():
    main()
