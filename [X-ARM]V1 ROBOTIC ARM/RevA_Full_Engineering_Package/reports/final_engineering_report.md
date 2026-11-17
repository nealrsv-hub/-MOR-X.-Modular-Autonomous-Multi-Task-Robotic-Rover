# MOR-ARM Rev A — engineering prototype report

17 November 2026. Four arm axes plus one powered gripper. Intended MOR-X subsystem. **This is an executable digital prototype package, not a manufacture release or a validated 50g robot.**

## Decision and requirement status

Selected architecture A: directly driven supported pitch joints, paired windowed PETG rails, external cable clips, a captive-screw removable gripper palm, and independently compliant tendon paths proposed for two sliding jaws. Architecture A scored 3.75/5 against B=3.20 and C=2.90; scores are engineering judgment. See [three complete-arm concepts](../concepts/architecture_selection.md).

Axis lengths are 95+80+50 = **225mm**. Shoulder datum is 85mm above the mounting plane. The provisional base is 96mm square with a 60mm-square M4 pattern. HOME is [0,75,-85,10,0] degrees; STOW is [0,110,-130,20,0]. The arm has five positional servo envelopes, 31 printed part instances and 49 modeled component/reference objects. Printed full-density volume corresponds to **264.2g** PETG; slicer mass/time and as-built mass are not verified. Moving mass allocations and allowances are in [mass_budget.json](../mechanical/mass_budget.json).

The 225mm geometric reach target is met in the axis design. **50g at full horizontal reach is not accepted**, and 100g remains a stretch target with no physical qualification. Rev A's proposed operating scope is stationary, near-torso manipulation in screened poses, initially unloaded; this is a revised target requiring physical tests, not an approved payload rating. No autonomous driving while manipulating is supported.

**BOM estimate INR 7,877 exceeds INR 5,000 by INR 2,877.** Procurement is unresolved. [BOM and cost options](../bom/summary.md). No purchases were made and no unsafe power substitution was used to conceal the overrun.

## Mechanical calculations

For gravity torque, tau_j = g sum(m_i * horizontal distance from joint j to COM_i). The planar model uses 60g upper structure at 75mm, 55g elbow motor at 95mm, 32g forearm at 60mm, 14g wrist motor at its joint, 40g tool at 35mm, and 50g payload at 50mm beyond the wrist. These are explicit allocations, not measured weights. COM offsets normal to the links, backlash and motor gear compliance are not modeled; verify measured assembly COMs before use.

Horizontal static shoulder/elbow/wrist demand is **0.361 / 0.139 / 0.038Nm**. With the 1.3 screening multiplier it is **0.469 / 0.180 / 0.050Nm**. Comparison limits are 0.277/0.277/0.053Nm, using an unverified 30% of quoted stall torque. These are not manufacturer continuous ratings. The shoulder fails even before a credible duty-cycle rating exists. A shoulder drive would need at least 0.469Nm usable torque in this load case; dividing by 0.30 implies about 15.9kgf-cm stall under this same provisional policy, not a procurement recommendation.

The optional k=0.30N/mm, 28mm-free-length spring predicts only 0.064Nm assistance at horizontal with the proposed 25mm moving radius and 30mm fixed anchor. Assistance varies strongly with pose; zero is credited. A spring guard, tether, force measurement and over-center test remain necessary.

Full-section beam screening gives nominal upper stress 1.09MPa and 0.128mm deflection; the windowed BRep FEA is more relevant. A 40mm bearing-support span converts the screened shoulder moment to an approximate 11.7N couple. This is not a bearing-life, bolt-preload or bracket-capacity proof. See [calculations](../test_results/engineering.json) and [payload sweep](../test_results/load_sensitivity.csv).

## Optimization and structural evidence

An 81-point thickness/height/web search selected 4x18mm rails with 4mm web material. It is a constrained parametric sweep, not topology optimization. Exact CAD comparison with the same final end reinforcements shows upper rail-pair mass 35.39→23.19g (34.5% reduction) and forearm pair 25.63→15.60g (39.1%). These are rail-pair improvements, not total-arm savings. The earlier surrogate excludes exact hardware/reinforcement and must not replace the final mass allocations.

Actual STEP-derived right-rail meshes were solved with CalculiX C3D10 elements at nominal 3mm and 2mm mesh sizes. E=1400MPa, nu=0.38 and 8MPa allowable are illustrative isotropic PETG assumptions. Fixed proximal zones and distributed tip forces reproduce half the respective joint moment. Upper fine-mesh mean tip displacement is **0.456mm**, peak von Mises **2.64MPa**; displacement change is 0.16%. Forearm values are **0.210mm**, **2.09MPa**, and 1.43%. Forearm meshes use straight midside geometry to avoid inverted curved elements around slots; quadratic displacement interpolation remains. Stress convergence, FDM anisotropy, creep/fatigue and complete joint/bolt contact capacity are not established. Bracket and complete-assembly FEA remain NOT RUN.

## Gripper and collision verification

Nominal pad opening is 25mm; a 10.25mm spool at 70deg takes up 12.52mm per tendon. An assumed 1.2N per jaw with friction coefficient 0.4 supports about 98g in a static friction calculation, providing approximately 1.96 margin for 50g before dynamics. At 60% assumed transmission efficiency, torque is 0.041Nm. These values require real friction, spring and force tests.

The independent series-spring paths offer an adaptation hypothesis; the current simulation constrains jaws equally and does not prove adaptive object grasp. A spring does not limit maximum force. A calibrated slip mechanism, actual return springs, measured horn interfaces and stop details remain unresolved. The FSR is a contact detector with an uncalibrated threshold, not a force measurement.

The closure test found interference with the original servo bridge; the bridge/servo were raised to clear the fingers. The before-fix record is preserved. The final model passes HOME all-pairs solid checks, 21 HOME-STOW snapshots and 6 symmetric jaw-closure snapshots. These are selected-path samples, not continuous/full-range collision certification. Screw heads, flexible wires, actual servo ears and rover geometry are absent.

## Electronics and control

The [wiring diagram](../electronics/wiring.svg) and [electrical specification](../electronics/design.md) define a separate protected 5V servo bus and regulated logic supply, common star ground, independent physical power cutoff, its normally-closed auxiliary input, FSR input and 5V UART. Three 2.5A standard-servo and two 0.8A micro-servo screening allowances total **9.1A**, or 45.5W at 5V. At 6.4V/85% efficiency this needs about 8.36A from the battery, before logic/rover loads. Actual battery/BMS, fuse coordination and UBEC heat/ripple must be tested. Existing LM2596 capacity and MOR-X pin availability are not assumed.

Firmware compiles for Nano ATmega328P: 14,466 flash bytes and 1,179 global RAM bytes, leaving 869 bytes for stack/locals. It ships locked with CALIBRATION_VERIFIED=false. Nonblocking cubic motion, FK/IK, limits, contact stop, heartbeat/rover freshness interlocks, fault latching, command-point teach/repeat and a 250ms watchdog are included. Tests compile the same portable controller header. Physical PWM timing, watchdog reset behavior and servo calibration are NOT RUN. PICK/PLACE mean close/open at the current pose; the stored example adds movement but does not claim autonomous perception or a validated grasp. [Protocol](../firmware/PROTOCOL.md).

MuJoCo ran 20.38s of HOME/STOW, yaw and gripper movement with torque limits and an attached point payload. Peak tracking error was 1.40deg, against an 8deg diagnostic threshold; saturated sample count 0. Static inverse dynamics matches the analytical model within 5.6e-17Nm. Matching two models with shared assumptions is consistency evidence, not measured accuracy. The separate floor object was not successfully grasped or transferred; physical pick-and-place remains NOT RUN.

## Execution register

| Check | Result | Evidence |
|---|---|---|
| Native CAD solid validity | PASS | [test_results/cad_validation.json](../test_results/cad_validation.json) |
| Native / STEP / STL reopening | PASS | [test_results/export_validation.json](../test_results/export_validation.json) |
| HOME collision | PASS | [test_results/cad_interference.json](../test_results/cad_interference.json) |
| HOME-STOW collision | PASS | [test_results/cad_motion.json](../test_results/cad_motion.json) |
| Jaw stroke collision | PASS | [test_results/gripper_clearance.json](../test_results/gripper_clearance.json) |
| Upper rail FEA | PASS | [test_results/fea_results.json](../test_results/fea_results.json) |
| Forearm rail FEA | PASS | [test_results/fea_forearm_results.json](../test_results/fea_forearm_results.json) |
| 50g horizontal torque | FAIL | [test_results/engineering.json](../test_results/engineering.json) |
| MuJoCo statics and trajectory | PASS | [test_results/mujoco_results.json](../test_results/mujoco_results.json) |
| Python kinematics and delivery checks | PASS | [test_results/pytest.xml](../test_results/pytest.xml) |
| Controller / mock MOR-X | PASS | [test_results/native_core.log](../test_results/native_core.log) |
| Stored pick/place command sequence | PASS | [test_results/mock_mor_x.log](../test_results/mock_mor_x.log) |
| AVR compilation | PASS | [test_results/firmware_compile.log](../test_results/firmware_compile.log) |
| Budget | FAIL | [bom/bom.csv](../bom/bom.csv) |
| Purchased fit / fastener access | NOT RUN | [reports/risks.md](../reports/risks.md) |
| Bracket and complete assembly stress | NOT RUN | [reports/risks.md](../reports/risks.md) |
| Physical payload / grasp / thermal / electrical cutoff | NOT RUN | [reports/risks.md](../reports/risks.md) |
| MOR-X stability / chassis clearance | NOT RUN | [reports/risks.md](../reports/risks.md) |
| Full-range collision / asymmetric grasp | NOT RUN | [reports/risks.md](../reports/risks.md) |
| Manufacturing qualification | NOT RUN | [reports/risks.md](../reports/risks.md) |

The [machine-readable register](../test_results/test_matrix.csv) also records method, configuration, tool, limitations and follow-up. Native logs, solver inputs, meshes, displacement/stress outputs, simulation traces and pytest XML are retained.

## Files, reproducibility and release gaps

Open [MOR_ARM_RevA.FCStd](../cad/MOR_ARM_RevA.FCStd), [STOW](../cad/MOR_ARM_Stow.FCStd) or [exploded model](../cad/MOR_ARM_Exploded.FCStd). [Complete STEP](../step/MOR_ARM_complete.step), per-part STEP/STL, [print manifest](../assembly/print_manifest.csv), [part drawing PDF](../drawings/part_drawings.pdf) and [axis dimensions](../drawings/axis_dimensions.svg) are supplied. Native files contain generated named solids; edit parameters.json and the Python source and regenerate. The native document does not contain a fully constrained CAD assembly or a sketch-feature history. Some geometry and firmware constants remain source-defined; changing parameters requires cross-file review and test reruns.

Per-part drawings include projected geometry and envelope dimensions, not fully toleranced production hole/fit schedules. Purchased dimensions are explicitly provisional where drawings were unavailable. Pitch hard stops, horn adapters, axial retention, complete fastener access and measured servo/FSR fits are release tasks. Do not label these files manufacture-ready. [Assembly and physical qualification](../assembly/build_and_verify.md), [risk register](risks.md), [MOR-X integration](../assembly/mor_x_integration.md).

The rover's real mass, CG, support polygon, mounting location, electrical pin map and battery ratings were absent. No actual stability or wheel/sensor clearance result is claimed. Restoring moment must exceed arm+payload overturning moment with a proposed static ratio >=1.5 on level ground, using the actual support edge and arm base offset. Fixed-base MuJoCo cannot supply that missing evidence.

Research compares SO-101, OpenMANIPULATOR-X, myCobot, published low-cost arms and underactuated grippers, plus sampled patents. [Original sources and prior art](../research/evidence.md). The combined design is custom, but novelty/patentability is unverified. Suggested research experiment: compare rigid versus independently compliant jaws on offset object placement while measuring slip, peak force and repeatability; then evaluate whether measured shoulder assistance changes thermal duty. Lacuna-generated hypotheses are labeled as hypotheses.

No software installation, hardware actuation/flashing, purchasing or publishing was performed. Remote Desktop Commander, Lacuna, Context7, web evidence and installed engineering tools were actually used; Cloud Environment runtime guidance was read, but no cloud runtime was attached. See [toolchain record](toolchain.md). Final previews are CAD-derived, not FreeCAD GUI screenshots.
