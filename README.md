# FreeCAD-Agent

Open-source AI CAD research framework for generating parametric 3D **FreeCAD** B-Rep models (`.FCStd`, `.STEP`, `.STL`) from textual descriptions, engineering specification tables, and cross-CAD feature prompts.

> Companion repository for **Part 2** of the *Agentic CAD Research Series* on **[jonahkadoko.com](https://www.jonahkadoko.com/ai-cad-freecad.php)**. See [docs/PRD.md](docs/PRD.md) for product requirements and [docs/lessons_learned_mcmaster_gears.md](docs/lessons_learned_mcmaster_gears.md) for the OEM KHK ground-truth accuracy audit.

---

## Validated B-Rep Benchmark Showcase

### 1. 303 Stainless Steel Spur Gear with Clamping Hub (`3757N46`)

| Isometric B-Rep View | Clamping Flexure & M3 Hub View |
|---|---|
| ![Spur Gear Isometric](examples/spur_gear_3757N46/SpurGear_3757N46_iso.png) | ![Spur Gear Clamping Hub](examples/spur_gear_3757N46/SpurGear_3757N46_top_clamp.png) |

- **Engineering Spec**: Module `1.0 mm`, `35` involute teeth (`20°` PA), `37.0 mm` OD, `6.0 mm` face width + `10.0 mm` clamping hub (`16.0 mm` overall), `8.0 mm` bore, `1.5 mm` flexure slit, coaxial `Ø3.4 mm` M3 clearance & `Ø2.5 mm` blind tap drill, `0.5 mm` chamfers.
- **Deterministic Validation**: `isValid() == True` · `1` watertight solid · `7,582.43 mm³` (`60.58 g`) · BoundBox `16.00 × 36.99 × 36.96 mm` (`37.00 mm` circumscribed OD).
- **Artifacts**: [`PROMPT.md`](examples/spur_gear_3757N46/PROMPT.md) · [`build_spur_gear_3757N46.py`](scripts/build_spur_gear_3757N46.py) · [`.STL` (3D Viewer)](examples/spur_gear_3757N46/SpurGear_3757N46.stl) · [`.STEP`](examples/spur_gear_3757N46/SpurGear_3757N46.step) · [`.FCStd`](examples/spur_gear_3757N46/SpurGear_3757N46.FCStd) · [`validation_report.json`](examples/spur_gear_3757N46/validation_report.json)

### 2. Hardened 4140 Right-Hand Helical Gear with Hub (`3598N161`)

| Isometric B-Rep View | `21.5°` Right-Hand Helix Profile |
|---|---|
| ![Helical Gear Isometric](examples/helical_gear_3598N161/HelicalGear_3598N161_iso.png) | ![Helical Gear Top Helix](examples/helical_gear_3598N161/HelicalGear_3598N161_top_helix.png) |

- **Engineering Spec**: Transverse Pitch Dia `20.0 mm` (`20` teeth, `20°` PA), `21.5°` Right-Hand (`RH`) helix (`159.51 mm` axial lead, `+18.06°` twist across `8.0 mm` face), `22.0 mm` OD, `17.0 mm × 10.0 mm` stepped hub (`18.0 mm` overall), `6.0 mm` round bore, `0.3 mm` chamfers.
- **Deterministic Validation**: `isValid() == True` · `1` watertight solid · `4,216.72 mm³` (`33.10 g`) · BoundBox `18.00 × 22.00 × 22.00 mm` (`22.00 mm` circumscribed OD).
- **Artifacts**: [`PROMPT.md`](examples/helical_gear_3598N161/PROMPT.md) · [`build_helical_gear_3598N161.py`](scripts/build_helical_gear_3598N161.py) · [`.STL` (3D Viewer)](examples/helical_gear_3598N161/HelicalGear_3598N161.stl) · [`.STEP`](examples/helical_gear_3598N161/HelicalGear_3598N161.step) · [`.FCStd`](examples/helical_gear_3598N161/HelicalGear_3598N161.FCStd) · [`validation_report.json`](examples/helical_gear_3598N161/validation_report.json)

---

## Architecture & Dual Execution Loop

Unlike mesh-only 3D AI generators that output non-editable triangle soups, **FreeCAD-Agent** synthesizes readable, parameterized FreeCAD Python scripts and validates the resulting OpenCASCADE B-Rep solids (`Part`, `PartDesign`, `fcgear`) using deterministic topological checks and viewport renders:

- **Cross-CAD Prompt Compilation**: Translates natural-language prompts, COTS catalog tables, and proprietary feature-tree instructions (e.g., Autodesk Fusion 360 prompts) into named `PARAMS` dictionaries and FreeCAD Python operations.
- **Dual Execution Modes**: Runs interactively inside a live FreeCAD session via `freecad-bridge` MCP (`App`/`Gui` pre-bound) or headlessly via `FreeCADCmd`.
- **Topological Self-Correction**: Verifies `Shape.isValid()`, single-solid manifoldness, axial/radial tolerances, and boolean padding (`x_pad = 0.2 mm`) to prevent coplanar OpenCASCADE kernel failures.

---

## Repository Structure

```text
ai-cad-freecad/
├── docs/               # Product Requirements Document (PRD.md) & architecture docs
├── examples/           # Curated public prompts, .FCStd/.STEP/.STL exports & renders
├── scripts/            # Parametric FreeCAD builder scripts (freecad-bridge & CLI)
├── src/                # Core FreeCAD-Agent Python package
├── tests/              # Automated unit & benchmark validation tests
├── .env.example        # Template for local environment variables
├── pyproject.toml      # Python package and dependency configuration
├── LICENSE             # MIT License
└── SECURITY.md         # Public repository data & credential safety policy
```

---

## Getting Started

### Prerequisites
- **Python 3.10+**
- **FreeCAD 0.21+ / 1.0+** (`FreeCADCmd` on `PATH` for headless execution, or FreeCAD GUI with `freecad-bridge` MCP for interactive runs)

### Installation & Testing

```powershell
# 1. Configure local environment variables (never commit .env)
Copy-Item .env.example .env

# 2. Activate virtual environment and install dependencies inside .venv
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"

# 3. Run unit & benchmark validation tests
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# 4. Rebuild CAD solids headlessly via FreeCADCmd
FreeCADCmd scripts\build_spur_gear_3757N46.py
FreeCADCmd scripts\build_helical_gear_3598N161.py
```

---

## License

Released under the [MIT License](LICENSE).
