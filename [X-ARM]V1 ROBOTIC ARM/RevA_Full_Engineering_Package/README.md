# MOR-ARM — Rev A digital engineering prototype

Four arm axes + powered gripper for MOR-X. 225mm geometric reach. Updated 17 November 2026.

**Prototype review only. Full-reach 50g shoulder torque FAILS; INR 7,877 estimated BOM exceeds INR 5,000. Physical payload, grasp, power and rover stability are not validated. Firmware ships locked.**

![CAD-derived HOME assembly](drawings/assembly_home.png)

- [Final engineering report](reports/final_engineering_report.md) — results, assumptions, failures and remaining release work.
- [FreeCAD HOME](cad/MOR_ARM_RevA.FCStd), [STOW](cad/MOR_ARM_Stow.FCStd), [exploded](cad/MOR_ARM_Exploded.FCStd), [complete STEP](step/MOR_ARM_complete.step).
- [Parametric source](cad/build_freecad.py), [parameters](mechanical/parameters.json), [STL print manifest](assembly/print_manifest.csv), [drawing PDF](drawings/part_drawings.pdf).
- [Electrical diagram](electronics/wiring.svg), [wiring/pins](electronics/design.md), [BOM](bom/summary.md).
- [Arduino firmware](firmware/mor_arm/mor_arm.ino), [protocol](firmware/PROTOCOL.md), [Python console](control/client.py), [MuJoCo model](simulations/mor_arm.xml).
- [Test matrix](test_results/test_matrix.csv), [build/qualification guide](assembly/build_and_verify.md), [MOR-X integration](assembly/mor_x_integration.md), [research](research/evidence.md).

Native CAD contains named generated solids. Edit JSON/Python and regenerate; it is not a fully constrained native assembly. Drawings are prototype envelope drawings. Confirm purchased interfaces and complete hard stops, adapters, retention and fastener access before production printing.

## Offline reproduction

See [reproduce.ps1](reproduce.ps1). It uses the already-installed Windows FreeCAD/Arduino and WSL engineering environments, writes within this project, and neither installs packages nor uploads firmware. Review paths if moving this folder. Individual scripts can be run independently in the documented environments. Normal CAD edits require rerunning collision checks and affected FEA/tests.

`python control/client.py` starts the offline console. Opening a serial port is a separate hardware action and was not performed. Do not change the calibration lock to operate until the assembly/qualification gates are satisfied.
