# One-pager: FreeCAD-Agent

## 1. TL;DR
**FreeCAD-Agent** is an open-source AI CAD research project that autonomously generates parametric 3D mechanical parts and multi-piece models in FreeCAD from textual descriptions, engineering specification tables, and optional reference images. Built for engineering peers, visitors to `jonahkadoko.com`, and the open-source GitHub community, it bridges the gap between CAD-agnostic natural-language prompts (including commercial CAD instructions like Fusion 360 prompts or COTS catalog specs) and reproducible, inspectable, open-source B-Rep geometry (`.FCStd`, `.STEP`, `.STL`).

> [!IMPORTANT]
> Unlike mesh-generation AI models that output non-editable triangle soups, FreeCAD-Agent targets **parametric, feature-based B-Rep solids** (`Part`, `PartDesign`, `Sketcher`, and specialized workbenches like `FCGear`) with deterministic geometric validation and visual self-correction.

---

## 2. Goals

### Research & Portfolio Goals
- **Advance Open-Source AI CAD Research:** Establish a transparent, reproducible pipeline for translating structured and unstructured text prompts (plus reference images) into parametric FreeCAD Python scripts.
- **Cross-CAD Prompt Translation:** Demonstrate that prompts authored for proprietary assistants (e.g., Autodesk Fusion 360 Assistant prompts and McMaster-Carr specs in `data/`) can be reliably compiled into native FreeCAD geometry.
- **Public Technical Showcase:** Provide a clean, well-documented, public GitHub repository and companion showcase material for `jonahkadoko.com` that peers can inspect, benchmark, and run locally.

### User Goals
- **Text-to-B-Rep Generation:** Describe a mechanical piece or paste a part specification and receive a dimensionally accurate 3D solid without manually clicking through FreeCAD sketches and boolean trees.
- **Inspectable & Editable Output:** Obtain clean, parameterized Python build scripts and `.FCStd` files where dimensions (e.g., `Gear_Module`, `Num_Teeth`, `Bore_Dia`, `Hub_Width`) remain easy to modify.
- **Reproducible Verification:** View rendered multi-angle previews alongside automated geometric checks (bounding box, volume, solid validity) for every generated sample.

### Non-Goals
- **Organic / Sculpted Mesh Modeling:** Sculpting characters, artistic assets, or subdivision meshes (better suited to Blender).
- **Proprietary CAD Lock-in:** Generating closed-source macros that require paid commercial CAD licenses to execute.
- **Hosted Multi-Tenant SaaS (v1):** Running cloud FreeCAD compute clusters for anonymous web traffic; v1 is a local-first research framework with published artifacts, scripts, CAD exports, and visual benchmarks.

---

## 3. User stories

- **[US-001]** As an **AI CAD Researcher (Author)**, I want to feed textual part prompts and catalog markdown specs (such as `data/cad-sample-1/PROMPT2.md` and `data/cad-sample-2/PROMPT.md`) into an agentic FreeCAD loop so that I can benchmark prompt-to-CAD fidelity, error recovery, and geometric accuracy across mechanical features.
- **[US-002]** As an **Engineering Peer / Reviewer**, I want to inspect side-by-side inputs (text prompt + reference spec/image), generated FreeCAD Python code, validation metrics, and exported `.STEP`/`.FCStd` files on GitHub so I can evaluate how the agent plans feature trees and handles complex geometry like involute spur/helical teeth and clamping slits.
- **[US-003]** As a **Portfolio Visitor (`jonahkadoko.com`)**, I want to read clear case studies with visual renders and clean architectural diagrams showing how an AI agent reasons about mechanical design intent and builds real CAD pieces in FreeCAD.
- **[US-004]** As an **Open-Source Developer / Maker**, I want to clone the public repository, configure my `.env` API keys, and run FreeCAD-Agent (via interactive `freecad-bridge` MCP or headless `FreeCADCmd`) to generate custom parametric parts from my own text descriptions.

---

## 4. Functional requirements

### P0 — Core Text-to-FreeCAD Pipeline (MVP)

- **[FR-001]** **Multimodal & Textual Prompt Ingestion**: Parse natural-language CAD prompts, markdown specification tables, and optional reference images from sample directories (e.g., `data/cad-sample-*`) into a normalized Design Intent Specification.
  - **Notes**: Must handle both explicit step-by-step CAD instructions (including translating proprietary terminology like Fusion 360's "Extrude-Cut", "Hole tool", or "Base Revolve" into FreeCAD equivalents) and raw dimensional spec tables (e.g., pitch diameter, OD, bore type, pressure angle, helix angle).

- **[FR-002]** **Parametric Feature-Tree Planning**: Decompose the Design Intent Specification into an ordered sequence of parametric FreeCAD operations with named parameters at the top of the script.
  - **Notes**: Emphasizes engineering design intent—initializing an explicit parameter dictionary/variables (`Gear_Module`, `Num_Teeth`, `Hub_OD`, `Bore_Dia`) before constructing base blanks, involute/helical profiles (via `freecad.gears` / mathematical B-splines / `PartDesign`), cuts, circular patterns, holes, and chamfers.

- **[FR-003]** **Dual-Mode FreeCAD Execution Engine**: Execute generated FreeCAD Python scripts either interactively inside a live FreeCAD GUI session via `freecad-bridge` MCP or headlessly via `FreeCADCmd` subprocess execution.
  - **Notes**: In `freecad-bridge` mode, `App`/`FreeCAD` and `Gui`/`FreeCADGui` are pre-bound for live interactive modeling and viewport capture, with single-step undo safety. Headless CLI mode ensures standalone reproducibility for GitHub users and automated test suites.

- **[FR-004]** **Deterministic Geometric & Topological Validation**: Automatically inspect every generated shape in FreeCAD to verify `Shape.isValid()`, solid count (`len(Shape.Solids) == 1` per piece), non-zero volume, and bounding-box tolerances against target specifications.
  - **Notes**: Catches common LLM CAD failure modes immediately—such as open wires, broken boolean cuts, misaligned sketch planes, through-bores cutting the wrong axis, or chamfers failing on tight topological edges—and feeds structured diagnostics back to the agent.

- **[FR-005]** **Agentic Self-Correction Loop**: Automatically iterate on FreeCAD Python scripts up to `N` retries when Python exceptions, topological errors, or dimensional mismatches occur.
  - **Notes**: Uses execution stdout/stderr tracebacks and geometric check diffs so the agent repairs its own script without manual intervention before finalizing outputs.

- **[FR-006]** **Standard CAD & Documentation Artifact Export**: Save validated models as native `.FCStd` files alongside portable `.STEP` (B-Rep) and `.STL` (mesh) exports, paired with the clean `.py` generation script.
  - **Notes**: `.STEP` files allow GitHub visitors without FreeCAD installed to view 3D geometry directly in browser/CAD viewers, while `.STL` files render natively in GitHub's built-in 3D file viewer.

### P1 — Visual Verification & Research Benchmarking

- **[FR-007]** **Multi-View Viewport Rendering & VLM Critique**: Capture isometric, front, top, and section/side PNG renders from `FreeCADGui` (or offscreen renderer) and optionally pass them with reference images to a Vision-Language Model (VLM) for visual sanity checking.
  - **Notes**: Geometric bounding boxes alone cannot always detect subtle semantic errors (e.g., left-hand vs. right-hand helix angle, or clamping slit orientation relative to the M3 screw hole). Visual feedback closes the multimodal loop.

- **[FR-008]** **Benchmark Runner & Research Report Generator**: Run FreeCAD-Agent across a suite of `data/cad-sample-*` cases and emit a structured markdown benchmark summary (pass/fail, retry count, dimensional accuracy, runtime, and rendered thumbnails).
  - **Notes**: Directly supports AI CAD research publishing on GitHub and `jonahkadoko.com` by producing reproducible quantitative and qualitative metrics across prompt styles.

- **[FR-009]** **Public Repository Security & Hygiene**: Enforce strict separation between public code/curated benchmarks and local secrets or scratch outputs.
  - **Notes**: All API keys reside strictly in `.env` / `.env.local` (documented in `.env.example`), Python dependencies install strictly inside `.venv`, and `.gitignore` excludes FreeCAD backups (`*.FCBak`), logs, and temporary outputs.

### P2 — Multi-Piece Assemblies & Extended Capabilities

- **[FR-010]** **Multi-Piece Part Generation & Assembly Positioning**: Model multiple mating components from a single system prompt (e.g., meshing spur gears, gear + rack, or clamping gear + M3 socket head cap screw) and position them in a shared FreeCAD document.
  - **Notes**: Validates mating constraints such as shared module/pressure angle, opposite helix handedness on parallel shafts, and concentric shaft bores.

---

## 5. User experience

```mermaid
flowchart LR
    A["Input Prompt & Specs (Text + Optional Images)"] --> B["Intent Parser & Feature Planner"]
    B --> C["Parametric FreeCAD Python Generator"]
    C --> D["FreeCAD Execution (freecad-bridge / FreeCADCmd)"]
    D --> E{"Geometry & VLM Check"}
    E -- "Exception / Dimension Mismatch" --> F["Self-Correction Diagnostics"]
    F --> C
    E -- "Valid Solid" --> G["Export .py, .FCStd, .STEP, .STL & Renders"]
```

### Core User Journeys
- **CLI / Agent Run (Researcher & Developer):**
  1. User points FreeCAD-Agent at a prompt file or folder (e.g., `data/cad-sample-1`) or enters a direct text description.
  2. Agent extracts explicit parameters and plans the parametric feature tree (base blank, gear profile, bore, hub features, holes, chamfers).
  3. Agent executes the generated script in FreeCAD, checks solid validity and target bounding box (`37 mm x 37 mm x 16 mm` for Sample 1), self-corrects any topological edge/sketch errors, and exports `.FCStd`, `.STEP`, `.STL`, and PNG previews.
- **GitHub & Portfolio Exploration (Visitor / Peer):**
  1. Visitor lands on the public GitHub repo (or companion article on `jonahkadoko.com`).
  2. Visitor browses curated sample runs showing the exact input prompt, the generated parametric FreeCAD Python script, interactive 3D `.STL` previews on GitHub, and benchmark notes on how the agent solved each feature.

---

## 6. Narrative
Jonah is researching how modern AI agents reason about mechanical CAD—moving beyond toy cubes and brackets toward real industrial components like a 35-tooth stainless steel spur gear with a flexure clamping slit and dual clearance/tapped M3 screw holes, or a 20-tooth 21.5° right-hand helical gear. Previously, prompts written for commercial CAD assistants like Fusion 360 had to be manually translated and debugged step-by-step whenever a boolean cut missed a face or an involute tooth pattern failed to close.

With **FreeCAD-Agent**, Jonah drops a prompt and catalog specification into `data/`, runs the pipeline, and watches the agent synthesize a clean, parameterized FreeCAD Python script. Inside FreeCAD (connected live via `freecad-bridge`), the blank revolves, the gear teeth cut cleanly across the face width, and the validation check catches that a chamfer radius exceeded the remaining tooth tip land—automatically backing off the chamfer and re-running until the solid passes `isValid()` and matches the exact 18 mm overall width. When Jonah pushes the clean run to GitHub and shares findings on `jonahkadoko.com`, peers can immediately view the rendered 3D `.STL` in their browser, inspect the readable Python feature script, or clone the repo to test their own textual CAD prompts.

---

## 7. Success metrics

| Metric | Target (v1 Research Baseline) | How Measured |
|---|---|---|
| **Valid Solid Rate (`Pass@k`)** | 100% on baseline catalog samples within `k <= 3` self-correction turns | `Shape.isValid() == True` and `len(Shape.Solids) == 1` per piece |
| **Dimensional Accuracy** | Bounding box (X, Y, Z) within ±0.5 mm (or ±1%) of specified OD and Overall Width | Automated comparison of `Shape.BoundBox` against parsed spec parameters |
| **Parametric Modifiability** | 100% of generated scripts expose top-level named parameters | Static AST/lint check verifying key dimensions are variables, not magic numbers |
| **Zero Secret / Artifact Leakage** | 0 secrets, `.env` files, or `.FCBak` files tracked in git | Automated pre-commit / repo audit (`data-security` & `maintain-repo` checks) |
| **Public Reproducibility** | Visitors can view outputs without setup or reproduce locally in < 10 min | Documented quickstart in `README.md` + committed `.STEP`/`.STL`/`.py` examples |

---

## 8. Milestones & sequencing

1. **Phase 1 — Repository Initialization & Public Foundation**
   - Initialize git, `.venv`, standard project directories (`src/`, `docs/`, `tests/`, `scripts/`, `.agent/`), `pyproject.toml`, MIT `LICENSE`, `SECURITY.md`, `.gitignore`, and commit `docs/PRD.md`.
2. **Phase 2 — Core FreeCAD Execution & Validation Harness**
   - Build the FreeCAD runner (`freecad-bridge` + headless `FreeCADCmd` adapter), geometric validator (`isValid`, volume, bounding box, center of mass), and multi-format exporter (`.FCStd`, `.STEP`, `.STL`, viewport PNGs).
3. **Phase 3 — Text-to-FreeCAD Agent & Baseline Samples (`cad-sample-1` & `cad-sample-2`)**
   - Implement prompt/spec ingestion, parametric script synthesis, and the self-correction loop; validate end-to-end on the clamping spur gear (`3757N46`) and right-hand helical gear (`3598N161`).
4. **Phase 4 — Visual Critique, Benchmark Suite & Public Showcase**
   - Add VLM render inspection, expand sample prompts (multi-piece / mating parts), generate benchmark reports, and polish public documentation for GitHub and `jonahkadoko.com`.
