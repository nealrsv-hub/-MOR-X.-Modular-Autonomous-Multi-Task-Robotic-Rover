# X-ARM V1 GitHub project status — 17 November 2026

## Imported and verified
- `cad/L1ARM.V1.FCStd`: original 123,405-byte FreeCAD main assembly, source SHA-256 `64f6ba7ed06b5091da9f7335c638d1e900b98f8e4eac4e77001b4f16ee837e50`
- `cad/build_freecad.py`: actual geometry generator for Rev A (not executed as part of GitHub upload)
- `mechanical/parameters.json`: original configuration with dimensions and explicit assumptions
- Planning and safety documentation, preliminary BOM and test plan

## Still pending
- Alternate native CAD views `MOR_ARM_Stow.FCStd`, `MOR_ARM_Exploded.FCStd` and redundant RevA filename
- STEP/STL exports, full drawings, firmware, simulation files, actual test evidence and manufacturing report
- Full private-file and third-party license checks before other assets are copied

## Critical design limitations
- **Shoulder torque screen FAIL** at 50g and full extension (0.469 vs 0.277 N·m provisional screen).
- **Budget target FAIL**: latest local BOM estimate ₹7,877 vs ₹5,000 cap.
- **Hardware qualification NOT RUN**: do not print as production, energize actuators, or infer real payload capability from simplified models.
- **Private pre-filing status**: retain the repository as private until patent/prior-art and publication review.

Source archived in the existing local `MOR-X/Robotic Arm { X - ARM }` folder; the canonical named CAD copy is also under `MOR-X/[X-ARM]V1 ROBOTIC ARM/cad/`.
