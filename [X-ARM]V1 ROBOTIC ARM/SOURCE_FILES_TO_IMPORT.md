# X-ARM V1 — source-file migration tracker

**Last verified:** 17 November 2026. The original engineering workspace remains intact. Review all candidate files for private data, licensing and pre-filing confidentiality before uploading. **Keep this repository private pending a targeted patent/prior-art review.**

| Original or expected artifact | GitHub destination | Current state |
|---|---|---|
| `L1ARM.V1.FCStd` — actual FreeCAD main assembly | [`cad/L1ARM.V1.FCStd`](cad/L1ARM.V1.FCStd) | **IMPORTED**; 123,405 bytes; exact local Git blob SHA matches |
| `cad/build_freecad.py` — geometry generator | [`cad/build_freecad.py`](cad/build_freecad.py) | **IMPORTED** |
| `mechanical/parameters.json` — source parameters | [`mechanical/parameters.json`](mechanical/parameters.json) | **IMPORTED** |
| `MOR_ARM_RevA.FCStd` | `cad/` | Original exists locally and is byte-identical to main; redundant GitHub copy not required |
| `MOR_ARM_Exploded.FCStd` | `cad/` | Not imported; real local file available |
| `MOR_ARM_Stow.FCStd` | `cad/` | Not imported; real local file available |
| STEP/STL exports and dimensioned drawings | `step/`, `stl/`, `drawings/` | Pending review/import |
| Firmware and controller source | `firmware/`, `control/` | Pending review/import |
| Digital twin and simulations | `simulations/` | Pending review/import |
| Actual tests and analysis evidence | `test_results/`, `reports/` | Pending review/import |
| Detailed updated sourcing and BOM | `bom/` | Pending review/import; latest local estimate ₹7,877 |

## Integrity

SHA-256 for the imported FreeCAD main assembly:
`64f6ba7ed06b5091da9f7335c638d1e900b98f8e4eac4e77001b4f16ee837e50`

Git blob SHA-1 for that exact binary:
`61e323627f8254c0aa682278081f582cc702c447`

The verified binary was copied to the existing laptop MOR-X project under `[X-ARM]V1 ROBOTIC ARM/cad/` **without changing or overwriting** the original.

## Qualification blockers

The arm is a digital Rev A prototype, **not** cleared for manufacture/powered use. The full-horizontal-reach shoulder torque screen fails at 50 g; latest budget estimate exceeds ₹5,000. No real-world payload, thermal, current or rover mounting verification has been claimed.

## Before further import

1. Scan additional source files, logs, diagrams and CAD metadata for credentials, email/phone/student identifiers, absolute private paths and secrets.
2. Exclude .FCBak, FreeCAD backup files, binaries, tool caches and internal machine details.
3. Respect `GITHUB_UPLOAD_EXCLUSIONS.json` in the local MOR-X project and its confidentiality notice.
4. Verify licensing and provenance of any third-party artifacts.
5. Import validated source and reproducible evidence, and update this tracker with commit links.
