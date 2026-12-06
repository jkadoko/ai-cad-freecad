# Accuracy Audit & Lessons Learned: McMaster-Carr Gear Benchmarks

## 1. OEM Cross-Reference & Ground-Truth Identification

Both McMaster-Carr metric gear benchmarks (`Country of Origin: Japan`) correspond to standard stock gears manufactured by **Kohara Gear Industry (KHK)**. Cross-referencing against OEM KHK engineering tables allows us to evaluate generated FreeCAD B-Rep solids against both **prompt text** and **physical factory ground truth**:

| Sample | McMaster P/N | OEM KHK P/N | Part Description | Precision & Material |
|---|---|---|---|---|
| **Sample 1** | `3757N46` | **KHK `SUSF1-35`** | Metric 20° Spur Gear with **F-Loc** Keyless Clamping Hub ($m=1, z=35$) | JIS N8, SUS303 Stainless Steel |
| **Sample 2** | `3598N161` | **KHK `KHG1-20R`** | High-Power Ground Helical Gear, Right-Hand $21^\circ30'$ ($m_t=1, z=20$) | JIS N6, SCM440 (AISI 4140), 50–60 HRC |

### Visual Comparison: `v1` (Prompt-Faithful) vs. `v2` (OEM F-Loc Physical)

| `v1` Prompt Baseline (`PROMPT2.md`) — Top View | `v2` OEM F-Loc (`SUSF1-35`) — Top View |
|---|---|
| ![SpurGear_3757N46 v1 Top Clamp](assets/SpurGear_3757N46_top_clamp.png) | ![SpurGear_3757N46 v2 F-Loc Top Clamp](assets/SpurGear_3757N46_v2_FLoc_top_clamp.png) |

| `v2` OEM F-Loc (`SUSF1-35`) — Isometric | Helical Gear `3598N161` (`KHG1-20R`) — Isometric |
|---|---|
| ![SpurGear_3757N46 v2 F-Loc Isometric](assets/SpurGear_3757N46_v2_FLoc_iso.png) | ![HelicalGear_3598N161 Isometric](assets/HelicalGear_3598N161_iso.png) |

---

## 2. Quantitative & Geometric Accuracy Audit

### 2.1 Sample 1: `3757N46` / KHK `SUSF1-35` (`v1` vs. `v2` Refinement)
- **`v1` Prompt Baseline:** [scripts/build_spur_gear_3757N46.py](../scripts/build_spur_gear_3757N46.py)
- **`v2` OEM F-Loc Refinement:** [scripts/build_spur_gear_3757N46_v2_floc.py](../scripts/build_spur_gear_3757N46_v2_floc.py)

| Specification | OEM / McMaster Ground Truth | `v1` (Prompt-Faithful) | `v2` (OEM F-Loc Physical) |
|---|---|---|---|
| **Topological Validity** | Single manifold solid | `isValid = True`, `Solids = 1` | `isValid = True`, `Solids = 1` |
| **Circumscribed OD / Pitch Dia** | `37.00 mm` / `35.00 mm` | `37.0000 mm` / `35.00 mm` | `37.0000 mm` / `35.00 mm` |
| **Overall Width / Hub OD / Bore** | `16.00 mm` / `19.00 mm` / `8.00 mm` | `16.0000 mm` / `19.00 mm` / `8.00 mm` | `16.0000 mm` / `19.00 mm` / `8.00 mm` |
| **Circumferential Flexure Slot** | Yes (separates C-clamp collar from web) | Omitted in prompt | **`1.0 mm` transverse relief kerf** (`4.0 mm` C-bridge) |
| **M3 Screw Seat & Position** | Sub-flush SHCS counterbore (`K=6.0, J=4.5`) | Simple `Ø 3.4 mm` clearance (`y=6.5, x=11.0`) | **`Ø 6.0 mm` flat counterbore** (`y=6.0, x=11.5`) |
| **Bare Gear Body Mass** | ~`59.0 g` (excl. ~`1.25 g` M3×12 SHCS) | `60.58 g` | **`58.75 g`** |
| **Total Mass w/ Included M3 Screw** | **`60.3 g`** (`0.0603 kg` KHK catalog) | `61.83 g` (`+2.54%`) | **`60.00 g` (`-0.50%`)** |

> [!IMPORTANT]
> **Mass & Mechanics Insight (`v1` vs. `v2`):**
> KHK ships `SUSF1-35` with its stainless steel M3 socket head cap screw installed (`~1.25 g`). Adding the `1.0 mm` circumferential flexure relief kerf and `Ø 6.0 mm` SHCS counterbore in `v2` removed `1.83 g` of un-machined hub steel (`60.58 g -> 58.75 g`), bringing total assembly mass (`58.75 g + 1.25 g = 60.00 g`) within **`0.30 g` (`0.5%`)** of KHK's `60.3 g` factory specification while making the clamping collar genuinely compliant.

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
4. **Catalog Mass (Including Sub-Hardware) as a Ground-Truth Checksum:** Comparing $\rho \cdot V_{\text{B-Rep}} + m_{\text{fasteners}}$ against published catalog mass (`60.00 g` vs `60.3 g` on `v2`; `33.10 g` vs `34 g` on Sample 2) independently verifies internal bores, counterbores, reliefs, face widths, and tooth depths.
5. **Machining-Order Booleans (`Pass@1` Reliability):** Embedding rim/bore chamfers in the 2D base revolve profile before cutting teeth—and offsetting saw-cut reliefs (`0.5 mm` off the gear web) and boolean tooth cutters (`±0.2 mm` into open air)—achieved **Pass@1 across all 3 runs (0 retries)**.
6. **Cylindrical Wall-Thickness Inequalities on Cross-Drilled Hubs:** Enforce $y_{\text{screw}} - r_{\text{hole}} > r_{\text{bore}} + t_{\text{min}}$, $\sqrt{y_{\min}^2 + z_{\text{seat}}^2} > r_{\text{bore}} + t_{\text{min}}$, and $\sqrt{(y_{\text{screw}} + r_{\text{tap}})^2 + z_{\text{bottom}}^2} < r_{\text{hub}} - t_{\text{min}}$ before boolean drilling.
7. **Programmatic + Orthographic Handedness Verification:** Because `LH` and `RH` helical gears share identical scalar mass, volume, and bounding boxes, combine explicit $\text{sign}(d\theta/dx)$ checks with orthographic top-view inspection (`/` tooth lean when axis is vertical).
