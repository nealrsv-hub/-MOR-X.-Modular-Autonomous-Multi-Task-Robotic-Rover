"""Patch the saved MOR-X V2.4 assemblies without rebuilding the unaffected modules."""
import argparse
import hashlib
import json
from pathlib import Path
from shutil import copy2

import FreeCAD as App
import Mesh
from FreeCAD import Vector as V

from base_geometry import (COLORS, D, DENSITY, P, ROOT, S, box,
                           drilled_plate, export_step, original_arm_source, placement)
from revision_geometry import CORRECTED, R, replacements

MASTER = 'MOR-X_V2.5_MASTER.FCStd'
CASES = [('freecad/MOR-X_MASTER.FCStd', 'freecad/' + MASTER, 'Corrected engineering prototype'),
         ('freecad/x-arm/MOR-X_ARM_STOW.FCStd', 'freecad/x-arm/MOR-X_ARM_STOW.FCStd', 'Arm stowed'),
         ('freecad/x-arm/MOR-X_ARM_FORWARD.FCStd', 'freecad/x-arm/MOR-X_ARM_FORWARD.FCStd', 'Arm forward'),
         ('freecad/x-arm/MOR-X_ARM_LATERAL.FCStd', 'freecad/x-arm/MOR-X_ARM_LATERAL.FCStd', 'Arm at +80° CAD yaw'),
         ('exploded/MOR-X_EXPLODED.FCStd', 'exploded/MOR-X_EXPLODED.FCStd', 'Exploded assembly')]
PART_DETAILS = {
    'XA_ShoulderCheekL': ('Shoulder cheek L · Rev B', 'PETG', 'arm', '67 × 12 × 44.5. Web thickness 4; +X slot ligament 4.3. Servo slot and M3 mounting datums retained.'),
    'XA_BasePlate': ('96 mm arm base · Rev B', 'PETG', 'arm', '96 × 96 × 5; original Ø4.4 on 60 square and 4 new Ø3.3 Ø6.4 × 90° countersinks.'),
    'XA_YawStop1': ('Anchored +yaw stop · Rev B', 'Aluminium', 'orange', '24 × 12 × 52 overall; 10 × 7 upright; 5 × 6 tip; 2 M3×0.5 upward from base, bore depth 6.2.'),
    'XA_YawStopM1': ('Anchored −yaw stop · Rev B', 'Aluminium', 'orange', '24 × 12 × 52 overall; 10 × 7 upright; 5 × 6 tip; 2 M3×0.5 upward from base, bore depth 6.2.'),
}


def change_part(obj, shape, label, material, color, dimensions, note):
    obj.Shape = shape
    obj.Label = label
    obj.MaterialSpec = material
    obj.DisplayRGB = ','.join(map(str, COLORS[color]))
    obj.DrawingDimensions = dimensions
    obj.ReferenceStatus = note
    obj.EstimatedMassKg = shape.Volume * DENSITY[material]


def bridge():
    ax, ay = D['arm_mount_xy']
    b0, b1 = D['arm_bridge_x']
    span = D['frame_xy'][1] / 2 - 1
    top = D['rail_bottom_z'] + P['specified']['rail_section']
    t = D['arm_bridge_t']
    px, py = S['arm_cad_mount_pitch_xy']
    pattern = [(ax + i * px / 2, ay + j * py / 2, 4.4) for i in (-1, 1) for j in (-1, 1)]
    interface = [(x, y, 5.5) for x in D['crossmember_x'] if b0 + 6 < x < b1 - 6 for y in (-104, -65, 65, 104)]
    blank = drilled_plate(b0, -span, top, b1 - b0, 2 * span, t, pattern + interface)
    return blank.cut([box(b0 + 23, y, top - 1, b1 - b0 - 46, 21, t + 2) for y in (-96, 75)]).removeSplitter()


def reserve(doc, parent, name, label, start, size, note):
    o = doc.addObject('Part::Box', name)
    parent.addObject(o)
    o.Label = label
    o.Length, o.Width, o.Height = size
    o.Placement = placement(*start)
    for key, value in [('MaterialSpec', 'Packaging reference'), ('ReferenceStatus', note), ('DrawingDimensions', str(size)),
                       ('DisplayRGB', ','.join(map(str, COLORS['wire']))), ('AnalysisRole', 'reference')]:
        o.addProperty('App::PropertyString', key, 'MOR-X')
        setattr(o, key, value)
    o.addProperty('App::PropertyFloat', 'EstimatedMassKg', 'MOR-X')
    o.EstimatedMassKg = 0.0
    return o


def patch(doc, corrected):
    for name, shape in corrected.items():
        label, mat, col, dimensions = PART_DETAILS[name]
        o = doc.getObject(name)
        change_part(o, shape.copy(), label, mat, col, dimensions, 'Rev B prototype. See arm geometry report and drawings for fit and bench verification.')

    ax, ay = D['arm_mount_xy']
    bx, by = R['baseline_arm_mount_xy']
    p = doc.XArm.Placement
    p.Base += V(ax - bx, ay - by, 0)
    doc.XArm.Placement = p
    doc.XArm.Label = '05 · X-ARM Rev B on authenticated Rev A frames'
    doc.XArm.addProperty('App::PropertyString', 'Revision', 'Provenance')
    doc.XArm.Revision = 'Rev B: LH cheek, base and two bolt-on stops'
    doc.XArm.addProperty('App::PropertyAngle', 'CatalogYawLimitCAD', 'Kinematics')
    doc.XArm.CatalogYawLimitCAD = R['yaw_limit_deg']
    doc.XArm.Warning = 'CAD-only ±80° yaw envelope. Full reach 50 g torque FAIL under the Rev A screen. Physical commissioning pending.'
    change_part(doc.ArmBridge, bridge(), '5 mm aluminium X-ARM bridge · V2.5', 'Aluminium', 'orange',
                '111 × 278 × 5, 60 mm M4 pattern centered at rover X110; 8 × Ø5.5 extrusion mounting holes.',
                'Centered M4 rows at X80 and X140 leave 5 mm to neighboring crossmember edges.')

    floor = D['rail_bottom_z'] + P['specified']['rail_section'] + D['electronics_deck_standoff'] + D['deck_t']
    span, rise = R['driver_vent_span_mm']
    vents = [box(x, y, floor + z, 5, span, rise) for x in (-54, 45) for y in R['driver_vent_y_minima'] for z in R['driver_vent_local_z']]
    guard = doc.ElectronicsGuard.Shape.cut(vents).removeSplitter()
    change_part(doc.ElectronicsGuard, guard, 'Vented PETG electronics side guards · V2.5', 'PETG', 'dark',
                '102 × 222 × 30; wall 3; 8 side vents 23 × 4 in addition to the roof and cable slots.',
                'Ventilation geometry only. Enclosed temperature and cover stiffness pending.')
    reserve(doc, doc.ElectronicsBay, 'ArmRegulatorKeepout', 'Arm regulator and harness reservation · size pending',
            R['arm_regulator_keepout_box_origin'], R['arm_regulator_keepout_box_size'],
            'Empty 48 × 20 × 14 mm allocation. Regulator, wires and thermal requirements remain pending.')
    doc.recompute()


def native_and_step(doc, obj, filename, folder=''):
    module = App.newDocument('MORX_Module')
    new = module.copyObject(obj, True)
    if obj.TypeId == 'App::Part' and obj.Name != 'XArm':
        new.Placement = obj.Placement
    elif obj.Name == 'XArm':
        new.Placement = App.Placement()
    module.recompute()
    out = ROOT / 'freecad' / folder / (filename + '.FCStd')
    out.parent.mkdir(parents=True, exist_ok=True)
    module.saveAs(str(out))
    for o in list(module.Objects):
        if getattr(o, 'AnalysisRole', '') == 'reference':
            module.removeObject(o.Name)
    module.recompute()
    export_step([new], ROOT / 'exports/step' / (filename + '.step'))
    App.closeDocument(module.Name)
    App.setActiveDocument(doc.Name)


def printable(o, file, flat=False):
    shape = o.Shape.copy()
    if flat:
        shape.rotate(V(), V(1, 0, 0), 90)
    b = shape.optimalBoundingBox(False, False)
    shape.translate(V(-b.XMin, -b.YMin, -b.ZMin))
    Mesh.Mesh(shape.tessellate(.1)).write(str(ROOT / 'exports/stl' / file))


def export_revised(doc):
    native_and_step(doc, doc.XArm, 'X-ARM_RevB', 'x-arm')
    native_and_step(doc, doc.ArmSupport, 'Arm_Mount', 'x-arm')
    native_and_step(doc, doc.Electronics, 'Electronics', 'electronics')
    for n in CORRECTED:
        o = doc.getObject(n)
        filename = n.removeprefix('XA_') + '_RevB'
        native_and_step(doc, o, filename, 'x-arm/components')
        if o.MaterialSpec == 'PETG':
            printable(o, filename + '.stl', flat='Cheek' in n)
    printable(doc.ElectronicsGuard, 'electronics_guard.stl')

    out = App.newDocument('MORX_ExportV25')
    names = ('Frame', 'Drivetrain', 'Electronics', 'ArmSupport', 'XArm', 'DroneCradle')
    groups = []
    for name in names:
        source = doc.getObject(name)
        copy = out.copyObject(source, True)
        copy.Placement = source.Placement
        groups.append(copy)
    for o in list(out.Objects):
        if getattr(o, 'AnalysisRole', '') == 'reference':
            out.removeObject(o.Name)
    out.recompute()
    export_step(groups, ROOT / 'exports/step/MOR-X_V2.5_Assembly.step')
    App.closeDocument(out.Name)


def comparison(source, corrected):
    review = App.newDocument('XARM_Stop_Comparison')
    for row, revision in enumerate(('Rev A', 'Rev B')):
        group = review.addObject('App::Part', 'Stop_' + revision.replace(' ', ''))
        group.Label = f'{revision} · yaw stop and shoulder cheek (zero yaw)'
        group.Placement = placement(x=row * 106)
        for name, color in [('XA_YawStopM1', 'orange'), ('XA_BasePlate', 'aluminium'), ('XA_ShoulderCheekL', 'arm')]:
            shape = corrected[name] if row else source[name]
            o = review.addObject('Part::Feature', name + str(row))
            group.addObject(o)
            o.Shape = shape.copy()
            o.Label = f'{revision} {name.removeprefix("XA_")}'
            o.addProperty('App::PropertyString', 'DisplayRGB', 'MOR-X')
            o.DisplayRGB = ','.join(map(str, COLORS[color]))
            o.addProperty('App::PropertyString', 'AnalysisRole', 'MOR-X')
            o.AnalysisRole = 'physical'
    review.recompute()
    review.saveAs(str(ROOT / 'freecad/x-arm/X-ARM_Stop_Comparison.FCStd'))
    App.closeDocument(review.Name)


def inherit_assets(baseline):
    native = ('chassis/Chassis', 'drivetrain/Drivetrain', 'drone_cradle/Storage_Cradle',
              'wearable_controllers/Left_Controller', 'wearable_controllers/Right_Controller')
    paths = [f'freecad/{suffix}.FCStd' for suffix in native]
    paths.extend(f'exports/step/{Path(suffix).name}.step' for suffix in native)
    # The guard is regenerated after patching. The other unchanged meshes are copied as baseline inputs.
    paths.extend(str(path.relative_to(baseline)) for path in (baseline / 'exports/stl').glob('*.stl')
                 if path.name != 'electronics_guard.stl')
    for relative in paths:
        target = ROOT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        copy2(baseline / relative, target)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--baseline', type=Path, default=ROOT.parent / R['baseline_folder'])
    parser.add_argument('--arm-source', type=Path)
    parser.add_argument('--master-only', action='store_true', help='Generate the master without other pose or export files.')
    args = parser.parse_args()
    for folder in ['analysis', 'exports/step', 'exports/stl', 'freecad/x-arm', 'exploded']:
        (ROOT / folder).mkdir(parents=True, exist_ok=True)
    App.ParamGet('User parameter:BaseApp/Preferences/Document').SetInt('CountBackupFiles', 0)
    original = original_arm_source(args.arm_source)
    arm = App.openDocument(str(original))
    old = {k: arm.getObject(k.removeprefix('XA_')).Shape.copy() for k in CORRECTED}
    new = replacements(old)
    App.closeDocument(arm.Name)
    for n, sh in new.items():
        if not sh.isValid() or len(sh.Solids) != 1:
            raise ValueError(f'{n} is not one valid solid.')
    if not args.master_only:
        inherit_assets(args.baseline)
    hashes = {}
    for incoming, output, label in CASES[:1] if args.master_only else CASES:
        file = args.baseline.resolve() / incoming
        hashes[incoming] = hashlib.sha256(file.read_bytes()).hexdigest()
        doc = App.openDocument(str(file))
        patch(doc, new)
        doc.Label = 'MOR-X V2.5 · ' + label
        doc.saveAs(str(ROOT / output))
        print(f'Saved {output}', flush=True)
        if output.endswith(MASTER) and not args.master_only:
            export_revised(doc)
        App.closeDocument(doc.Name)
    if not args.master_only:
        comparison(old, new)
    for path, digest in hashes.items():
        assert hashlib.sha256((args.baseline / path).read_bytes()).hexdigest() == digest
    (ROOT / 'analysis/baseline_file_sha256.json').write_text(json.dumps(hashes, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
