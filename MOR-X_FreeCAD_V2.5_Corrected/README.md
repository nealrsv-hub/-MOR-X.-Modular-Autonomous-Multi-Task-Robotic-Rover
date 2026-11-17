# MOR-X V2.5 corrected engineering prototype

Open the [FreeCAD master](freecad/MOR-X_V2.5_MASTER.FCStd) in FreeCAD 1.1.4. The V2.5 revision derives from the saved V2.4 assembly. It retains the original chassis, four drive stations, authentic X-ARM frames and the provision for the professor’s drone. Rev B corrects the disconnected cheek and the two unanchored yaw stops. The arm bridge and electronics side guards have targeted layout updates. The fresh revision is staged separately from V2.4 and the authenticated Rev A file.

![Assembled and exploded V2.5 rover from FreeCAD](renders/MOR-X_Review_Overview.png)

| Deliverable | Files |
|---|---|
| Corrected assembly and module exports | [Master](freecad/MOR-X_V2.5_MASTER.FCStd) · [Full STEP](exports/step/MOR-X_V2.5_Assembly.step) · [X-ARM Rev B](freecad/x-arm/X-ARM_RevB.FCStd) · [Exploded CAD](exploded/MOR-X_EXPLODED.FCStd) |
| Rev B native components | [Left cheek](freecad/x-arm/components/ShoulderCheekL_RevB.FCStd) · [Recessed base](freecad/x-arm/components/BasePlate_RevB.FCStd) · [Positive stop](freecad/x-arm/components/YawStop1_RevB.FCStd) · [Negative stop](freecad/x-arm/components/YawStopM1_RevB.FCStd) |
| Arm configurations | [Stowed](freecad/x-arm/MOR-X_ARM_STOW.FCStd) · [Forward](freecad/x-arm/MOR-X_ARM_FORWARD.FCStd) · [Lateral +80°](freecad/x-arm/MOR-X_ARM_LATERAL.FCStd) · [Before/after stop geometry](freecad/x-arm/X-ARM_Stop_Comparison.FCStd) |
| Engineering demo | [Assembly animation](renders/MOR-X_Assembly.gif) · [Exploded image](exploded/01_exploded.png) · [Shoulder close-up](renders/14_corrected_shoulder.png) · [Wheel mounting](renders/15_mecanum_mount.png) · [Stop comparison](renders/MOR-X_Stop_Comparison.png) · [View list](renders/VIEW_INDEX.md) |
| Parts and fabrication review | [19-sheet drawing pack](drawings/MOR-X_Drawing_Pack.pdf) · [Updated BOM](bom/MOR-X_BOM.csv) · [Cut schedule](bom/fabrication_cut_list.csv) |
| Verification | [Acceptance matrix](analysis/verification.md) · [Design comparison](analysis/design_comparison.md) · [Yaw and cheek root causes](analysis/arm_geometry.md) · [Shoulder torque](analysis/shoulder_torque.md) · [Motor and driver](analysis/motor_driver.md) · [Mass and CG](analysis/mass_and_cg.md) · [Physical tests](analysis/unresolved_physical_tests.md) |

The model represents a corrected prototype CAD. **Stock shoulder full-reach lifting still fails the 50 g near-horizontal analytical screen.** The CAD-only yaw result, narrower unsprung analytical torque envelope and raised-pin spring study guide the next steps. The prototype has no physical pass claim.

## Reproduce the changes

Run from the V2.5 directory. `build_morx.py` patches the existing V2.4 native files and copies unaffected subassemblies and exports. `parameters.json` carries the revision dimensions and the original asset hash. For a relocated workspace pass `--baseline` to the build and `--arm-source` to the build and FreeCAD validation scripts. The original `mechanical/parameters.json` belongs beside its `cad/` folder. The read-only original failures and prior hashes are in `analysis/baseline/` and `analysis/baseline_file_sha256.json`.

```powershell
$fc = 'C:/Program Files/FreeCAD 1.1/bin'
$env:PYTHONDONTWRITEBYTECODE = '1'
& "$fc/python.exe" source/arm_geometry_audit.py
& "$fc/python.exe" source/build_morx.py
& "$fc/python.exe" source/validation.py
& "$fc/python.exe" source/arm_sweep.py
python source/engineering_screen.py
& "$fc/python.exe" source/drawings.py
$env:MORX_DEMO_ROOT = (Get-Location).Path
& "$fc/freecad.exe" (Join-Path $env:MORX_DEMO_ROOT 'source/render_views.FCMacro')
```

Run `source/drawings.py --compose`, `source/compose_demo.py` and `source/plot_screen.py` using the installed WSL Python foundation environment for the PDF, styled review image, GIF and numerical plot. The desktop macro saves the staged presentation state and leaves the master open. All geometry projections, BRep tests and meshing run in FreeCAD. The inverse spring search and force-case screening are deterministic Python. OpenMDAO 3.45.2 was available on WSL. The max–min bolt layout has a closed-form solution, and the small discrete spring search needs no additional solver. No files or settings on the original models are written by these workflows.
