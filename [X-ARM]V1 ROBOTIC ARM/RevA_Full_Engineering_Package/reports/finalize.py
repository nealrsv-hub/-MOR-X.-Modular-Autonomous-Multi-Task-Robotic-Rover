"""Assemble a traceable local delivery from executed result files; no hardware I/O."""
from pathlib import Path
import json,csv,math,sys,hashlib,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def write(p,s):(ROOT/p).write_text(s,encoding='utf-8')
P=read('mechanical/parameters.json');cad=read('test_results/cad_validation.json')
eng=read('test_results/engineering.json');sim=read('test_results/mujoco_results.json')
fea=read('test_results/fea_results.json');fore=read('test_results/fea_forearm_results.json')
opt=read('optimization/cad_comparison.json')
bom=list(csv.DictReader((ROOT/'bom/bom.csv').open()))
total=sum(float(r['subtotal_INR']) for r in bom)
printed=[r for r in cad['parts'] if r['kind']=='printed'];active={r['name'] for r in printed}
# Remove obsolete generated part exports only, with resolved project containment.
stale=[]
for directory,suffix in [('stl','.stl'),('step','.step'),('cad','.brep'),('drawings','.svg')]:
    for p in (ROOT/directory).glob('*'+suffix):
        if p.stem in {'UpperSpacer86','ForeSpacer71','GripperServoCradle','FingerBackboneL','FingerBackboneR'}:
            resolved=p.resolve();assert ROOT.resolve() in resolved.parents
            stale.append(str(p.relative_to(ROOT)));resolved.unlink()
write('test_results/export_cleanup.json',json.dumps({'obsolete_generated_files_removed':stale},indent=2))
with (ROOT/'assembly/print_manifest.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['part','quantity','solid_density_mass_g','STL','note'])
    for r in printed:w.writerow([r['name'],1,round(r['mass_g_PETG_if_printed'],3),'stl/'+r['name']+'.stl',r['note']])

# Audit known printed moving assemblies against explicit mass allowances.
groups={'upper':('Upper','ElbowMount','CounterbalanceMoving','CableClip0'),
        'forearm':('Fore','WristMount','CableClip1'),
        'tool':('WristOutput','QuickChange','TendonSpool','Jaw')}
alloc={'upper':60,'forearm':32,'tool':40};massrows=[]
for group,prefix in groups.items():
    members=[r for r in printed if r['name'].startswith(prefix)]
    known=sum(r['mass_g_PETG_if_printed'] for r in members)+(14 if group=='tool' else 0)
    massrows.append({'group':group,'allocation_g':alloc[group],'known_prints_plus_grip_motor_g':known,
      'remaining_for_hardware_wires_pads_g':alloc[group]-known,'COM_along_link_mm':P[group+'_com_mm'],
      'parts':[r['name'] for r in members]})
write('mechanical/mass_budget.json',json.dumps({'groups':massrows,'status':'PROVISIONAL; weigh assemblies and locate COM before operation','printed_total_g':cad['printed_mass_g_full_density']},indent=2))
write('bom/summary.md',f'''# Procurement status — 17 November 2026

**Estimated total: INR {total:,.0f}; budget INR 5,000; overrun INR {total-5000:,.0f}. Procurement is NOT approved or complete.**

Prices were researched on 16 November 2026. See `bom.csv` for item-level links and uncertainty. Shipping, clone authenticity, stock and print quotes require confirmation. The INR 4,200 original Hobbywing 10A 2–6S listing supports a 5V design; similarly named 6V-minimum or 3–14S products are not equivalent.

Other items total INR {total-4200:,.0f}. Meeting INR 5,000 with everything else unchanged requires a verified suitable UBEC at no more than INR {5000-(total-4200):,.0f}. The user's INR 1,699 supply estimate would still produce INR {total-4200+1699:,.0f}. Do not meet the cap by undersizing power wiring, removing cutoff protection or substituting continuous-rotation servos.

Three defensible paths: obtain a verified lower-cost 5V/2S high-current regulator and a real print quote; reuse existing parts only after their availability/load capacity is confirmed; or revise the budget. A stronger shoulder drive for 50g at full reach is an additional cost and mechanical redesign, not included here. No item was purchased.
''')
tests=[]
def test(name,tool,method,status,evidence,limitations,followup=''):
    tests.append(dict(test=name,tool=tool,configuration='Rev A, 95/80/50mm, HOME 0/75/-85/10, 50g screening payload',method=method,status=status,evidence=evidence,limitations=limitations,followup=followup))
test('Native CAD solid validity','FreeCAD 1.1.4','cad/build_freecad.py','PASS' if cad['all_solids_valid'] else 'FAIL','test_results/cad_validation.json','Generated BReps, not constrained assembly or verified purchased fits')
test('Native / STEP / STL reopening','FreeCAD / Mesh','cad/check_exports.py',read('test_results/export_validation.json')['status'],'test_results/export_validation.json','Native object count, STEP validity and closed STL solids; no slicer/printer qualification')
for name,file,method in [('HOME collision','cad_interference','all-pairs Boolean common'),('HOME-STOW collision','cad_motion','21 poses'),('Jaw stroke collision','gripper_clearance','6 symmetric closure poses')]:
    test(name,'FreeCAD',method,read('test_results/'+file+'.json')['status'],'test_results/'+file+'.json','0.05mm3 threshold; excludes unmodeled screws/cables and measured purchased details','Manual full-travel check and tolerance audit')
for name,result,file in [('Upper rail',fea,'fea_results'),('Forearm rail',fore,'fea_forearm_results')]:
    test(name+' FEA','Gmsh / CalculiX 2.21','mechanical/run_fea.py'+(' --component forearm' if name=='Forearm rail' else ''),result['convergence_status'],'test_results/'+file+'.json','3mm/2mm C3D10, isotropic PETG, ideal fixed end; displacement convergence only','Coupon calibration, creep, bolts and bracket analysis')
test('50g horizontal torque','Python statics','mechanical/analyze.py','FAIL','test_results/engineering.json','Shoulder exceeds assumed 30% stall usable torque; no spring credit','Restrict reach or redesign shoulder and requalify')
test('MuJoCo statics and trajectory','MuJoCo '+sim['tool'].split()[-1],'simulations/run_mujoco.py',sim['tracking_status'],'test_results/mujoco_results.json','Approximate masses/inertia and capsules; no validated grasp or rover dynamics')
pytest=ET.parse(ROOT/'test_results/pytest.xml').getroot()
suites=[pytest] if pytest.tag=='testsuite' else list(pytest.iter('testsuite'))
count=sum(int(s.get('tests',0)) for s in suites);failed=sum(int(s.get('failures',0))+int(s.get('errors',0)) for s in suites)
test('Python kinematics and delivery checks','pytest','python -m pytest tests --junitxml=test_results/pytest.xml','PASS' if failed==0 else 'FAIL','test_results/pytest.xml',str(count)+' cases; includes randomized FK/IK, boundaries, trajectories and artifact consistency')
native=(ROOT/'test_results/native_core.log').read_text()
test('Controller / mock MOR-X','g++','g++ -std=c++11 -Wall -Wextra -Werror tests/test_core.cpp; test_core','PASS' if 'PASS native firmware' in native else 'FAIL','test_results/native_core.log','Same controller header; mocked heartbeat/stationary/FSR; no serial electrical test')
mock=(ROOT/'test_results/mock_mor_x.log').read_text()
test('Stored pick/place command sequence','g++ portable controller','tests/mock_mor_x.cpp reads control/pick_place_commands.txt','PASS' if 'PASS mock MOR-X' in mock else 'FAIL','test_results/mock_mor_x.log','Eight commands and time-based motion; no object contact, serial hardware or validated grasp')
compilelog=(ROOT/'test_results/firmware_compile.log').read_text(encoding='utf-8-sig')
test('AVR compilation','Arduino CLI','arduino-cli compile --fqbn arduino:avr:nano --build-path test_results/avr-build firmware/mor_arm','PASS' if 'Sketch uses' in compilelog else 'FAIL','test_results/firmware_compile.log','Compiled only; CALIBRATION_VERIFIED=false; no flashing or pulse timing measurement')
test('Budget','CSV arithmetic','sum quantities x unit prices','FAIL' if total>5000 else 'PASS','bom/bom.csv','INR '+str(int(total))+'; partly estimated, not a guaranteed delivered quote')
for name,reason in [('Purchased fit / fastener access','Servo ears, shafts, horns and FSR batch dimensions missing'),('Bracket and complete assembly stress','No validated bolted contact model or FDM material data'),('Physical payload / grasp / thermal / electrical cutoff','No physical arm or authorized hardware actuation'),('MOR-X stability / chassis clearance','Actual rover mass, CG, support polygon, CAD and pin map absent'),('Full-range collision / asymmetric grasp','Only selected paths and symmetric jaw motion checked'),('Manufacturing qualification','No print coupons, tolerances or actual hardware fit confirmed')]:
    test(name,'Pending','Not performed','NOT RUN','reports/risks.md',reason,'Complete before build release')
with (ROOT/'test_results/test_matrix.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,tests[0]);w.writeheader();w.writerows(tests)
write('test_results/test_matrix.json',json.dumps(tests,indent=2))
matrix='\n'.join('| '+r['test']+' | '+r['status']+' | ['+r['evidence']+'](../'+r['evidence']+') |' for r in tests)
write('reports/final_engineering_report.md',f'''# MOR-ARM Rev A — engineering prototype report

17 November 2026. Four arm axes plus one powered gripper. Intended MOR-X subsystem. **This is an executable digital prototype package, not a manufacture release or a validated 50g robot.**

## Decision and requirement status

Selected architecture A: directly driven supported pitch joints, paired windowed PETG rails, external cable clips, a captive-screw removable gripper palm, and independently compliant tendon paths proposed for two sliding jaws. Architecture A scored 3.75/5 against B=3.20 and C=2.90; scores are engineering judgment. See [three complete-arm concepts](../concepts/architecture_selection.md).

Axis lengths are 95+80+50 = **225mm**. Shoulder datum is 85mm above the mounting plane. The provisional base is 96mm square with a 60mm-square M4 pattern. HOME is [0,75,-85,10,0] degrees; STOW is [0,110,-130,20,0]. The arm has five positional servo envelopes, {len(printed)} printed part instances and {len(cad['parts'])} modeled component/reference objects. Printed full-density volume corresponds to **{cad['printed_mass_g_full_density']:.1f}g** PETG; slicer mass/time and as-built mass are not verified. Moving mass allocations and allowances are in [mass_budget.json](../mechanical/mass_budget.json).

The 225mm geometric reach target is met in the axis design. **50g at full horizontal reach is not accepted**, and 100g remains a stretch target with no physical qualification. Rev A's proposed operating scope is stationary, near-torso manipulation in screened poses, initially unloaded; this is a revised target requiring physical tests, not an approved payload rating. No autonomous driving while manipulating is supported.

**BOM estimate INR {total:,.0f} exceeds INR 5,000 by INR {total-5000:,.0f}.** Procurement is unresolved. [BOM and cost options](../bom/summary.md). No purchases were made and no unsafe power substitution was used to conceal the overrun.

## Mechanical calculations

For gravity torque, tau_j = g sum(m_i * horizontal distance from joint j to COM_i). The planar model uses 60g upper structure at 75mm, 55g elbow motor at 95mm, 32g forearm at 60mm, 14g wrist motor at its joint, 40g tool at 35mm, and 50g payload at 50mm beyond the wrist. These are explicit allocations, not measured weights. COM offsets normal to the links, backlash and motor gear compliance are not modeled; verify measured assembly COMs before use.

Horizontal static shoulder/elbow/wrist demand is **{eng['static_Nm'][0]:.3f} / {eng['static_Nm'][1]:.3f} / {eng['static_Nm'][2]:.3f}Nm**. With the 1.3 screening multiplier it is **{eng['screen_dynamic_Nm'][0]:.3f} / {eng['screen_dynamic_Nm'][1]:.3f} / {eng['screen_dynamic_Nm'][2]:.3f}Nm**. Comparison limits are 0.277/0.277/0.053Nm, using an unverified 30% of quoted stall torque. These are not manufacturer continuous ratings. The shoulder fails even before a credible duty-cycle rating exists. A shoulder drive would need at least {eng['screen_dynamic_Nm'][0]:.3f}Nm usable torque in this load case; dividing by 0.30 implies about {eng['screen_dynamic_Nm'][0]/.3/.0980665:.1f}kgf-cm stall under this same provisional policy, not a procurement recommendation.

The optional k=0.30N/mm, 28mm-free-length spring predicts only {eng['spring_at_horizontal_Nm']:.3f}Nm assistance at horizontal with the proposed 25mm moving radius and 30mm fixed anchor. Assistance varies strongly with pose; zero is credited. A spring guard, tether, force measurement and over-center test remain necessary.

Full-section beam screening gives nominal upper stress {eng['upper_nominal_stress_MPa']:.2f}MPa and {eng['upper_point_load_deflection_mm']:.3f}mm deflection; the windowed BRep FEA is more relevant. A 40mm bearing-support span converts the screened shoulder moment to an approximate {eng['bearing_moment_couple_N_at_40mm']:.1f}N couple. This is not a bearing-life, bolt-preload or bracket-capacity proof. See [calculations](../test_results/engineering.json) and [payload sweep](../test_results/load_sensitivity.csv).

## Optimization and structural evidence

An 81-point thickness/height/web search selected 4x18mm rails with 4mm web material. It is a constrained parametric sweep, not topology optimization. Exact CAD comparison with the same final end reinforcements shows upper rail-pair mass {opt['links'][0]['baseline_pair_g']:.2f}→{opt['links'][0]['selected_pair_g']:.2f}g ({opt['links'][0]['mass_reduction_pct']:.1f}% reduction) and forearm pair {opt['links'][1]['baseline_pair_g']:.2f}→{opt['links'][1]['selected_pair_g']:.2f}g ({opt['links'][1]['mass_reduction_pct']:.1f}%). These are rail-pair improvements, not total-arm savings. The earlier surrogate excludes exact hardware/reinforcement and must not replace the final mass allocations.

Actual STEP-derived right-rail meshes were solved with CalculiX C3D10 elements at nominal 3mm and 2mm mesh sizes. E=1400MPa, nu=0.38 and 8MPa allowable are illustrative isotropic PETG assumptions. Fixed proximal zones and distributed tip forces reproduce half the respective joint moment. Upper fine-mesh mean tip displacement is **{abs(fea['results'][-1]['mean_tip_z_mm']):.3f}mm**, peak von Mises **{fea['results'][-1]['peak_von_mises_MPa']:.2f}MPa**; displacement change is {100*fea['displacement_mesh_change_fraction']:.2f}%. Forearm values are **{abs(fore['results'][-1]['mean_tip_z_mm']):.3f}mm**, **{fore['results'][-1]['peak_von_mises_MPa']:.2f}MPa**, and {100*fore['displacement_mesh_change_fraction']:.2f}%. Forearm meshes use straight midside geometry to avoid inverted curved elements around slots; quadratic displacement interpolation remains. Stress convergence, FDM anisotropy, creep/fatigue and complete joint/bolt contact capacity are not established. Bracket and complete-assembly FEA remain NOT RUN.

## Gripper and collision verification

Nominal pad opening is 25mm; a 10.25mm spool at 70deg takes up 12.52mm per tendon. An assumed 1.2N per jaw with friction coefficient 0.4 supports about 98g in a static friction calculation, providing approximately 1.96 margin for 50g before dynamics. At 60% assumed transmission efficiency, torque is 0.041Nm. These values require real friction, spring and force tests.

The independent series-spring paths offer an adaptation hypothesis; the current simulation constrains jaws equally and does not prove adaptive object grasp. A spring does not limit maximum force. A calibrated slip mechanism, actual return springs, measured horn interfaces and stop details remain unresolved. The FSR is a contact detector with an uncalibrated threshold, not a force measurement.

The closure test found interference with the original servo bridge; the bridge/servo were raised to clear the fingers. The before-fix record is preserved. The final model passes HOME all-pairs solid checks, 21 HOME-STOW snapshots and 6 symmetric jaw-closure snapshots. These are selected-path samples, not continuous/full-range collision certification. Screw heads, flexible wires, actual servo ears and rover geometry are absent.

## Electronics and control

The [wiring diagram](../electronics/wiring.svg) and [electrical specification](../electronics/design.md) define a separate protected 5V servo bus and regulated logic supply, common star ground, independent physical power cutoff, its normally-closed auxiliary input, FSR input and 5V UART. Three 2.5A standard-servo and two 0.8A micro-servo screening allowances total **9.1A**, or 45.5W at 5V. At 6.4V/85% efficiency this needs about 8.36A from the battery, before logic/rover loads. Actual battery/BMS, fuse coordination and UBEC heat/ripple must be tested. Existing LM2596 capacity and MOR-X pin availability are not assumed.

Firmware compiles for Nano ATmega328P: 14,466 flash bytes and 1,179 global RAM bytes, leaving 869 bytes for stack/locals. It ships locked with CALIBRATION_VERIFIED=false. Nonblocking cubic motion, FK/IK, limits, contact stop, heartbeat/rover freshness interlocks, fault latching, command-point teach/repeat and a 250ms watchdog are included. Tests compile the same portable controller header. Physical PWM timing, watchdog reset behavior and servo calibration are NOT RUN. PICK/PLACE mean close/open at the current pose; the stored example adds movement but does not claim autonomous perception or a validated grasp. [Protocol](../firmware/PROTOCOL.md).

MuJoCo ran {sim['simulated_seconds']:.2f}s of HOME/STOW, yaw and gripper movement with torque limits and an attached point payload. Peak tracking error was {sim['max_tracking_error_deg']:.2f}deg, against an 8deg diagnostic threshold; saturated sample count {sim['saturated_sample_count']}. Static inverse dynamics matches the analytical model within {sim['max_static_difference_Nm']:.2g}Nm. Matching two models with shared assumptions is consistency evidence, not measured accuracy. The separate floor object was not successfully grasped or transferred; physical pick-and-place remains NOT RUN.

## Execution register

| Check | Result | Evidence |
|---|---|---|
{matrix}

The [machine-readable register](../test_results/test_matrix.csv) also records method, configuration, tool, limitations and follow-up. Native logs, solver inputs, meshes, displacement/stress outputs, simulation traces and pytest XML are retained.

## Files, reproducibility and release gaps

Open [MOR_ARM_RevA.FCStd](../cad/MOR_ARM_RevA.FCStd), [STOW](../cad/MOR_ARM_Stow.FCStd) or [exploded model](../cad/MOR_ARM_Exploded.FCStd). [Complete STEP](../step/MOR_ARM_complete.step), per-part STEP/STL, [print manifest](../assembly/print_manifest.csv), [part drawing PDF](../drawings/part_drawings.pdf) and [axis dimensions](../drawings/axis_dimensions.svg) are supplied. Native files contain generated named solids; edit parameters.json and the Python source and regenerate. The native document does not contain a fully constrained CAD assembly or a sketch-feature history. Some geometry and firmware constants remain source-defined; changing parameters requires cross-file review and test reruns.

Per-part drawings include projected geometry and envelope dimensions, not fully toleranced production hole/fit schedules. Purchased dimensions are explicitly provisional where drawings were unavailable. Pitch hard stops, horn adapters, axial retention, complete fastener access and measured servo/FSR fits are release tasks. Do not label these files manufacture-ready. [Assembly and physical qualification](../assembly/build_and_verify.md), [risk register](risks.md), [MOR-X integration](../assembly/mor_x_integration.md).

The rover's real mass, CG, support polygon, mounting location, electrical pin map and battery ratings were absent. No actual stability or wheel/sensor clearance result is claimed. Restoring moment must exceed arm+payload overturning moment with a proposed static ratio >=1.5 on level ground, using the actual support edge and arm base offset. Fixed-base MuJoCo cannot supply that missing evidence.

Research compares SO-101, OpenMANIPULATOR-X, myCobot, published low-cost arms and underactuated grippers, plus sampled patents. [Original sources and prior art](../research/evidence.md). The combined design is custom, but novelty/patentability is unverified. Suggested research experiment: compare rigid versus independently compliant jaws on offset object placement while measuring slip, peak force and repeatability; then evaluate whether measured shoulder assistance changes thermal duty. Lacuna-generated hypotheses are labeled as hypotheses.

No software installation, hardware actuation/flashing, purchasing or publishing was performed. Remote Desktop Commander, Lacuna, Context7, web evidence and installed engineering tools were actually used; Cloud Environment runtime guidance was read, but no cloud runtime was attached. See [toolchain record](toolchain.md). Final previews are CAD-derived, not FreeCAD GUI screenshots.
''')
write('README.md',f'''# MOR-ARM — Rev A digital engineering prototype

Four arm axes + powered gripper for MOR-X. 225mm geometric reach. Updated 17 November 2026.

**Prototype review only. Full-reach 50g shoulder torque FAILS; INR {total:,.0f} estimated BOM exceeds INR 5,000. Physical payload, grasp, power and rover stability are not validated. Firmware ships locked.**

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
''')
print(json.dumps({'report':'reports/final_engineering_report.md','printed_parts':len(printed),'component_objects':len(cad['parts']),'printed_mass_g':cad['printed_mass_g_full_density'],'budget_INR':total,'pytest_cases':count,'failed_pytests':failed,'matrix_rows':len(tests)},indent=2))
