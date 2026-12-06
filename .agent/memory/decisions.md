# Decision Log

| Date | Topic | Decision | Context |
|------|-------|----------|---------|
| 2026-12-05 | Public Data Boundary | Keep raw scraped references in `data/` gitignored; publish portable scripts, renders, and curated benchmarks in `docs/` & `examples/` | Prevents accidental copyright or local path leakage while giving GitHub and `jonahkadoko.com` visitors full reproducibility. |
| 2026-12-05 | Chamfer & Boolean Strategy | Turn blank/bore chamfers inside 2D base revolve profiles before cutting teeth, and pad boolean tooth cutters by `±0.2 mm` into non-coplanar air | Eliminates OpenCascade `makeChamfer` edge-index fragility and coplanar boolean failures, achieving Pass@1 on 35T spur and 20T helical gears. |
| 2026-12-05 | Helical Gear Module Disambiguation | Always check $d = m \cdot z$ (Transverse) vs. $d = m \cdot z / \cos\beta$ (Normal) against explicit Pitch Diameter | Avoided a +7.5% (`23.5 mm` vs `22.0 mm`) OD error on KHK `KHG1-20R` (`3598N161`), which uses a radial/transverse module system. |
| 2026-12-05 | Geometric Validation Metrics | Validate circumscribed radial OD ($2 \max \sqrt{y^2+z^2}$), mass ($\rho \cdot V$), and helix twist sign in addition to `Shape.BoundBox` | Odd-tooth gears ($z=35$) have smaller Cartesian bounding boxes than true OD, and LH/RH helical gears are indistinguishable by scalar bbox/volume alone. |
| 2026-12-05 | Prompt vs. Physical Fidelity | Maintain `v1` prompt-faithful baselines alongside `v2` OEM-accurate refinements when prompts omit mechanical reliefs/counterbores | `PROMPT2.md` omitted KHK `SUSF1-35`'s circumferential F-Loc flexure relief slot and M3 SHCS counterbore; keeping both highlights AI CAD prompt-vs-reality research insights. |
