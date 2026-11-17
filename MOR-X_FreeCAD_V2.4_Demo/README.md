# MOR-X V2.4 FreeCAD engineering demo

Open [MOR-X_MASTER.FCStd](freecad/MOR-X_MASTER.FCStd) in FreeCAD 1.1.4. The assembly includes six editable modules, authentic X-ARM V1 Rev A solids and joint frames, four 96 × 45 mm wheel models and both 7Semi MD-10116 drivers. The pair of controllers are independent CAD concepts. The translucent rear volume is the FPV storage reservation marked `MEASUREMENT_REQUIRED`.

![MOR-X presentation overview](renders/MOR-X_Review_Overview.png)

| Deliverable | Open |
|---|---|
| Engineering views and step-by-step assembly | [View index](renders/VIEW_INDEX.md) · [Assembly sequence](exploded/ASSEMBLY_SEQUENCE.md) · [Exploded FreeCAD](exploded/MOR-X_EXPLODED.FCStd) · [Assembly GIF](renders/MOR-X_Assembly.gif) |
| Actual X-ARM geometry in three review poses | [Stowed](freecad/x-arm/MOR-X_ARM_STOW.FCStd) · [Forward](freecad/x-arm/MOR-X_ARM_FORWARD.FCStd) · [Lateral static case](freecad/x-arm/MOR-X_ARM_LATERAL.FCStd) |
| Wearable controls | [Left rover controller](freecad/wearable_controllers/Left_Controller.FCStd) · [Right arm controller](freecad/wearable_controllers/Right_Controller.FCStd) |
| Fabrication review files | [15-sheet PDF](drawings/MOR-X_Drawing_Pack.pdf) · [Full STEP](exports/step/MOR-X_Assembly.step) · [BOM](bom/MOR-X_BOM.csv) · [Cut list](bom/fabrication_cut_list.csv) |
| Engineering evidence | [Fit verification](analysis/fit_report.md) · [Collision and sweep](analysis/collision_report.md) · [Mass and CG](analysis/mass_and_cg.md) · [Torque and current](analysis/motor_torque_check.md) · [Required measurements](analysis/unresolved_measurements.md) · [OpenMDAO chassis comparison](analysis/chassis_trade_study.md) · [Environment and sources](analysis/environment_and_sources.md) |
| Source-control review | [Proposed private GitHub additions](PROPOSED_GITHUB_ADDITIONS.md) |

**Prototype review.** The master arm pose is the authentic source home pose. The saved stow and extension cases use the same BReps with explicit local joint frames. The inherited full-reach shoulder torque screen fails at 50 g. A discrete yaw sweep also reports interference inside the existing arm at 50°, 55° and 60°. The lateral pose is a static packaging case. Check the measured motor/coupler fit, driver current, arm hardware, LiPo and drone dimensions before hardware use.

## Editing and reproduction

Native assembly placements, labels and primitive envelope dimensions can be edited in FreeCAD. Custom machined, profiled and printed BReps are individually selectable. Their driving dimensions and features are reproduced from [parameters.json](source/parameters.json) and [build_morx.py](source/build_morx.py). Edit those inputs and rebuild for those features. Estimated mass properties are calculated by the generator, so rebuild and revalidate after a geometry change.

Run the following in the staged folder on Windows. The builder and both verification scripts expect the original arm tree in the same workspace or repository. Supply `--arm-source` if the file is elsewhere, and keep `mechanical/parameters.json` next to its original `cad/` directory. The original untouched file is identified by SHA-256. The STEP and DXF supplier originals are in `source/vendor/`. If the references are absent, download `MD-10116.STEP` and `MD-10116.dxf` into that directory and name the STEP file `MD-10116.step`. [Official 7Semi files](https://7semi.com/7semi-vikram-453r6d-45v-3-6a-drv8871-dual-channel-motor-driver-2-channel/?setCurrencyId=1)

```powershell
$fc = 'C:/Program Files/FreeCAD 1.1/bin'
& "$fc/python.exe" source/build_morx.py
& "$fc/python.exe" source/validation.py
& "$fc/python.exe" source/arm_sweep.py
& "$fc/python.exe" source/drawings.py
$env:MORX_DEMO_ROOT = (Get-Location).Path
& "$fc/freecad.exe" (Join-Path $env:MORX_DEMO_ROOT 'source/render_views.FCMacro')
```

The final macro sets view colors, enables the native assembly nodes, writes the review views and saves the presentation state in the staged FreeCAD files. To compose the PDF and GIF, run `source/drawings.py --compose` and `source/compose_demo.py` with the existing WSL Python foundation environment. Use the WSL OpenMDAO environment to run `source/chassis_trade_study.py` after validation.

The working folder includes all local geometry and exports. Brackets, covers and wearables are preliminary engineering drawings. Mating hardware and dimensions that require measurement are listed in the fit and bench evidence reports.
