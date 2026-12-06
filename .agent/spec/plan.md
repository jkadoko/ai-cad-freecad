# Implementation Plan

## Current Task
Make existing gear builder scripts portable (removing hardcoded local paths) and build `v2` OEM-accurate **KHK `SUSF1-35` ("F-Loc") Spur Gear (`3757N46`)** in `scripts/build_spur_gear_3757N46_v2_floc.py` for comparison against the `v1` prompt-faithful baseline.

## Proposed Changes
- `scripts/build_spur_gear_3757N46.py` & `scripts/build_helical_gear_3598N161.py`:
  - Replace hardcoded `REPO_ROOT` with `Path(__file__).resolve().parents[1]` (fallback `Path.cwd()`).
- `scripts/build_spur_gear_3757N46_v2_floc.py`:
  - Add `1.0 mm` transverse circumferential flexure relief slot (`x = 6.0..7.0 mm`, `y >= -5.5 mm`) behind the `6.0 mm` gear web, leaving a `4.0 mm` compliant C-clamp bridge on `-Y` and a `9.0 mm` clamping collar (`x = 7.0..16.0 mm`).
  - Cut `0.8 mm` precision radial slit (`z = -0.4..+0.4 mm`) through `+Y` collar wall.
  - Position M3 screw at exact KHK `SUSF1-35` coordinates (`y = 6.0 mm`, `x = 11.5 mm` = `4.5 mm` from hub end) with coaxial `Ø 6.0 mm` flat-bottomed SHCS counterbore (`z >= +3.4 mm`), `Ø 3.4 mm` clearance hole (`z = 0..+3.8 mm`), and blind `M3×0.5` tap-drill hole (`Ø 2.5 mm`, `z = 0..-5.5 mm`).
- `docs/lessons_learned_mcmaster_gears.md`:
  - Append `v1` (Prompt-Faithful) vs. `v2` (OEM F-Loc Physical) validation & mass comparison.

## Verification
- `Shape.isValid() == True` and `len(Shape.Solids) == 1`
- `BoundBox.XLength == 16.0 mm`, circumscribed OD `37.0 mm`
- Mass comparison against KHK `SUSF1-35` catalog spec (`60.3 g`)
- Visual verification of circumferential flexure undercut and M3 SHCS counterbore in viewport renders
