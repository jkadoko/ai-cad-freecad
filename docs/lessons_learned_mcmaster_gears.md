# Accuracy Audit & Lessons Learned: McMaster-Carr Gear Benchmarks

## 1. OEM Cross-Reference & Ground-Truth Identification

Both McMaster-Carr metric gear benchmarks (`Country of Origin: Japan`) correspond to standard stock gears manufactured by **Kohara Gear Industry (KHK)**. Cross-referencing against OEM KHK engineering tables allows us to evaluate generated FreeCAD B-Rep solids against both **prompt text** and **physical factory ground truth**:

| Sample | McMaster P/N | OEM KHK P/N | Part Description | Precision & Material |
|---|---|---|---|---|
| **Sample 1** | `3757N46` | **KHK `SUSF1-35`** | Metric 20° Spur Gear with **F-Loc** Keyless Clamping Hub ($m=1, z=35$) | JIS N8, SUS303 Stainless Steel |
| **Sample 2** | `3598N161` | **KHK `KHG1-20R`** | High-Power Ground Helical Gear, Right-Hand $21^\circ30'$ ($m_t=1, z=20$) | JIS N6, SCM440 (AISI 4140), 50–60 HRC |

| Spur Gear `3757N46` (`SUSF1-35`) — Isometric | Spur Gear `3757N46` — Top Clamping View |
|---|---|
| ![SpurGear_3757N46 Isometric](assets/SpurGear_3757N46_iso.png) | ![SpurGear_3757N46 Top Clamp](assets/SpurGear_3757N46_top_clamp.png) |

| Helical Gear `3598N161` (`KHG1-20R`) — Isometric | Helical Gear `3598N161` — Top 21.5° RH Helix View |
|---|---|
| ![HelicalGear_3598N161 Isometric](assets/HelicalGear_3598N161_iso.png) | ![HelicalGear_3598N161 Top Helix](assets/HelicalGear_3598N161_top_helix.png) |

---

## 2. Quantitative & Geometric Accuracy Audit

### 2.1 Sample 1: `3757N46` / KHK `SUSF1-35` ([scripts/build_spur_gear_3757N46.py](../scripts/build_spur_gear_3757N46.py))

| Specification | OEM / McMaster Ground Truth | FreeCAD Model (`v1` Prompt Baseline) | Error / Status |
|---|---|---|---|
| **Topological Validity** | Single manifold solid (gear body) | `isValid = True`, `Solids = 1` | Exact Pass |
| **Pitch Diameter ($d$)** | `35.00 mm` ($m=1, z=35$) | `35.00 mm` | `0.00%` |
| **Outside Diameter ($d_a$)** | `37.00 mm` | `37.0000 mm` (circumscribed) | `0.00%` *(Cartesian bbox: `36.99 × 36.96 mm` due to odd $z=35$)* |
| **Root Diameter ($d_f$)** | `32.50 mm` ($h = 2.25\text{ mm}$) | `32.50 mm` (`dedCoeff = 1.25`) | `0.00%` |
| **Overall Width ($L$)** | `16.00 mm` (`6 mm` face + `10 mm` hub) | `16.0000 mm` | `0.00%` |
| **Hub OD / Bore Dia** | `19.00 mm` / `8.00 mm` (H7) | `19.00 mm` / `8.00 mm` | `0.00%` |
| **Physical Mass** | **`60.3 g`** (`0.0603 kg` KHK catalog) | **`60.58 g`** (`7582.43 mm³` @ `7.99 g/cm³`) | **`+0.46%` (`+0.28 g`)** |

> [!WARNING]
> **Critical Finding — "Prompt Fidelity" vs. "Physical Clamping Mechanics" on `3757N46`:**
> While `v1` achieved **100% fidelity to the input text prompt** and matched catalog mass within `0.46%`, auditing against KHK's actual **F-Loc (`SUSF1-35`)** drawing (`K = 6.0 mm` screw radial offset, `J = 4.5 mm` axial offset from hub end) reveals two functional omissions in the prompt itself:
> 1. **Missing Circumferential Flexure Relief Slot:** Cutting only an axial radial slit (`10 mm` deep) leaves both hub jaws rigidly attached to the `6 mm` solid gear web at $x = 6\text{ mm}$, preventing uniform shaft clamping. KHK's F-Loc hub adds a **`~1.0 mm` transverse circumferential relief slot** right behind the gear face ($x = 6..7\text{ mm}$), leaving a `9.0 mm` compliant C-clamp collar centered on $J = 4.5\text{ mm}$ from the hub face!
> 2. **Missing M3 Socket Head Cap Screw (SHCS) Counterbore:** Rather than a simple `Ø 3.4 mm` clearance hole exiting a curved cylinder, `SUSF1-35` machines a **`Ø 6.0 mm` flat-bottomed counterbore** at $K = 6.0\text{ mm}$ radial offset so the M3 cap screw head (`Ø 5.5 mm × 3.0 mm`) seats flat and sub-flush inside the `Ø 19.0 mm` hub swing envelope.

---

### 2.2 Sample 2: `3598N161` / KHK `KHG1-20R` ([scripts/build_helical_gear_3598N161.py](../scripts/build_helical_gear_3598N161.py))

| Specification | OEM / McMaster Ground Truth | FreeCAD Model Measurement | Error / Status |
|---|---|---|---|
| **Topological Validity** | Single manifold solid | `isValid = True`, `Solids = 1` | Exact Pass |
| **Module & Pressure Angle** | Transverse $m_t = 1.0$, Transverse $\alpha_t = 20^\circ$ | $m_t = 1.0$, $\alpha_t = 20.0^\circ$ | Exact OEM Standard Match |
| **Helix Angle & Hand** | $21^\circ30'$ (`21.5°`), **Right-Hand (RH)** | `21.5°` RH ($L = 159.508\text{ mm}$, $\Delta\theta = +18.06^\circ$) | Exact Kinematic Match |
| **Pitch / Outside / Root Dia** | `20.00 mm` / `22.00 mm` / `17.50 mm` | `20.00 mm` / `22.0000 mm` / `17.50 mm` | `0.00%` |
| **Overall / Face / Hub Width** | `18.00 mm` / `8.00 mm` / `10.00 mm` | `18.0000 mm` / `8.00 mm` / `10.00 mm` | `0.00%` |
| **Hub OD / Bore Dia** | `17.00 mm` / `6.00 mm` (H7) | `17.00 mm` / `6.00 mm` | `0.00%` |
| **Physical Mass** | **`34 g`** (`0.034 kg` KHK catalog) | **`33.10 g`** (`4216.72 mm³` @ `7.85 g/cm³`) | **`-2.6%` (`-0.9 g`)** |

---

## 3. Seven Architectural Lessons Learned for `FreeCAD-Agent`

1. **Two-Tier Accuracy (*Prompt Fidelity* vs. *Physical/Functional Fidelity*):** Engineer-written prompts frequently omit compliant reliefs (F-Loc undercut) and fastener seats (SHCS counterbore). Pairing text parsing with **multimodal VLM comparison against catalog photos** catches omitted functional features.
2. **Auto-Detect Transverse vs. Normal Helical Gear Conventions:** Test $d \stackrel{?}{=} m \cdot z$ (Transverse/Radial system, e.g., KHK `KHG`) vs. $d \stackrel{?}{=} \frac{m \cdot z}{\cos\beta}$ (Normal system) during prompt ingestion (`FR-001`) to avoid `7–15%` pitch-diameter errors.
3. **Circumscribed Radial OD Over Cartesian Bounding Boxes for Odd-Tooth Gears:** Odd tooth counts ($z=35$) place a tooth space opposite every tooth tip, shrinking `BoundBox.YLength` and `ZLength` below true OD. Always validate $2 \max_i \sqrt{y_i^2 + z_i^2}$.
4. **Catalog Mass as a Holistic Ground-Truth Checksum:** Comparing $\rho \cdot V_{\text{B-Rep}}$ against published catalog mass (`60.58 g` vs `60.3 g`; `33.10 g` vs `34 g`) independently verifies internal bores, pockets, face widths, and tooth depths.
5. **Machining-Order Booleans (`Pass@1` Reliability):** Embedding rim/bore chamfers in the 2D base revolve profile before cutting teeth—and padding boolean cutters by `±0.2 mm` into open air (`r_root = 8.75 mm > r_hub = 8.50 mm`)—eliminates OpenCascade edge-chamfer and coplanar-face failures.
6. **Cylindrical Wall-Thickness Inequalities on Cross-Drilled Hubs:** Enforce $y_{\text{screw}} - r_{\text{hole}} > r_{\text{bore}} + t_{\text{min}}$ and $\sqrt{(y_{\text{screw}} + r_{\text{hole}})^2 + z^2} < r_{\text{hub}} - t_{\text{min}}$ (and check counterbore seat clearance above the bore) before boolean drilling.
7. **Programmatic + Orthographic Handedness Verification:** Because `LH` and `RH` helical gears share identical scalar mass, volume, and bounding boxes, combine explicit $\text{sign}(d\theta/dx)$ checks with orthographic top-view inspection (`/` tooth lean when axis is vertical).
