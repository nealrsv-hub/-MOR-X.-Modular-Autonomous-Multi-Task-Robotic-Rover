# [X-ARM]V1 ROBOTIC ARM

**Parent:** [MOR-X](../README.md) — Modular Autonomous Multi-Task Robotic Rover  
**Subsystem:** X-ARM V1 / MOR-ARM Rev A  
**Current release:** Digital prototype for review; **NOT authorized for manufacturing or powering actuators**

## Main FreeCAD assembly (imported)

- [**Open/download original `L1ARM.V1.FCStd`**](cad/L1ARM.V1.FCStd) — verified 123,405-byte native FreeCAD document.
- [Python geometry generator](cad/build_freecad.py) — authoritative parametric CAD source.
- [CAD parameters](mechanical/parameters.json) — dimensions, nominal servo envelopes and assumptions.
- [CAD documentation and SHA-256](cad/README.md).

The main file is byte-for-byte identical to the local `MOR_ARM_RevA.FCStd` file. This is a real saved FreeCAD assembly of generated solids, **not** a fully constrained native feature-tree assembly. Edit the generator and parameters for geometric modifications. Local STOW/EXPLODED CAD and manufacturing exports are not yet uploaded; see the [migration tracker](SOURCE_FILES_TO_IMPORT.md).

## Requirements vs verified status

| Property | Target or current digital estimate | Status |
|---|---|---|
| Kinematic architecture | 4 arm axes + one powered gripper | CAD represented; not physically validated |
| Maximum geometric reach | 225 mm (20–25 cm target) | Derived from Rev A geometry |
| Initial 50 g full-reach payload | 50 g | **FAIL — shoulder torque screening** |
| Shoulder demand vs provisional allowance | ~0.469 vs ~0.277 N·m | **FAIL; assumed torque policy, not measured** |
| Hardware budget | ₹5,000 ceiling | **FAIL — newer quote totals ₹7,877** |
| FDM-printable modular links | Design intent | Full assembly/fit testing NOT RUN |
| Safe rover integration | Stationary manipulation and stow | Rover mounting/power/stability NOT RUN |

Read [current GitHub status](reports/STATUS.md) and [electrical safety notes](electronics/POWER_AND_SAFETY.md) before attempting build. Initial [BOM estimate](bom/README.md) is superseded by a newer local quote.

## Folder guide

- `cad/`, `step/`, `stl/`, `drawings/`: editable CAD and manufacturing files
- `mechanical/`: parameterization and engineering calculations
- `electronics/`, `firmware/`, `control/`: electronics and controls
- `simulations/`, `optimization/`, `tests/`, `test_results/`: model/testing evidence
- `bom/`, `assembly/`, `research/`, `reports/`: sourcing and documentation

## Confidentiality

**Private pre-filing work:** retain repository privacy and review patent/prior-art implications before public disclosure. Custom design does not prove novelty, and no patent filing is asserted. Do not commit personal information, API credentials, device secrets, backup files or confidential third-party artifacts.
