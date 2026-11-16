# [X-ARM]V1 ROBOTIC ARM

**Parent project:** [MOR-X](../README.md) — Modular Autonomous Multi-Task Robotic Rover  
**Subsystem:** X-ARM V1 (also referred to as MOR-ARM Level 1)  
**Project phase:** Design and prototyping, not a validated production arm

## Objectives and design targets

| Requirement | Planned target | Verification status |
|---|---|---|
| Motion | Base yaw, shoulder pitch, elbow pitch, wrist pitch | Not physically verified |
| End effector | Servo-driven adaptive gripper | Not physically verified |
| Overall reach | 20–25 cm | Design target |
| Initial object payload | 50 g | Design target |
| Stretch payload | 100 g | Conditional, after validation |
| Hardware cost ceiling | ₹5,000 INR | Planning estimate, not a procurement total |
| Construction | Lightweight, modular, FDM-printable | To be designed and validated |
| Rover operation | Foldable stow pose, safe mounting, stationary initial manipulation | Integration pending |

Four controlled arm axes plus an actuated gripper **do not** imply five independent pose degrees of freedom.

## Architecture

1. **Base and link mechanisms:** Compact base, shoulder and elbow, wrist connection and gripper mount.
2. **Electronics:** Suitable positional servos, separately rated current-capable servo supply, controller, wiring protection and optional force/contact sensor.
3. **Control:** Joint-limit handling, kinematics, safe motion sequencing, command timeout and stop behavior.
4. **Integration:** Mechanical mounting envelope, center-of-mass effects, rover power budget and communication.
5. **Verification:** CAD geometry, calculations, firmware build, simulations and later controlled physical measurements.

## File index

| Folder | Expected contents |
|---|---|
| `cad/` | Native editable FreeCAD/Fusion files |
| `step/`, `stl/`, `drawings/` | Manufacturing and drawing exports |
| `mechanical/` | Joint, bearing and mechanical calculations |
| `electronics/` | Wiring diagrams and power analysis |
| `firmware/` | Microcontroller source code and build instructions |
| `control/` | Kinematics, commands and host-side control |
| `simulations/`, `optimization/` | Reproducible models and optimization data |
| `tests/`, `test_results/` | Test definitions and actual evidence |
| `bom/` | Itemized costs, specifications and sourcing |
| `assembly/` | Assembly, calibration and safety procedures |
| `research/`, `reports/` | Design brief, comparison, evidence and reports |

## Known files to migrate (not included yet)

The earlier engineering work referenced `L1ARM.V1.FCStd` and `MOR_ARM_RevA.FCStd`. Do not assume either has been uploaded. Other possible source files, sketches, models and reports must be located and reviewed before committing. See [SOURCE_FILES_TO_IMPORT.md](SOURCE_FILES_TO_IMPORT.md).

**Safety:** Keep the rover stationary for initial manipulation. Verify servo voltage/current and joint limits. No physical hardware testing is claimed in this repository at this stage.
