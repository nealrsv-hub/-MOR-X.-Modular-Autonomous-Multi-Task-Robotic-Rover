"""Reopen and audit the saved FreeCAD assemblies. Run with FreeCAD Python."""
import argparse
from itertools import combinations
from math import cos, degrees, radians, sin, atan2
import json
from pathlib import Path

import FreeCAD as App
import Mesh
import Part
from FreeCAD import Vector as V

from base_geometry import D, S, U, ROOT, original_arm_source
from build_morx import MASTER
from revision_geometry import CORRECTED, R

ANALYSIS = ROOT / 'analysis'
VOLUME_TOL = 0.05  # mm^3; touching faces and small OCC tolerance artifacts are excluded
POSES = {'home': MASTER, 'stow': 'x-arm/MOR-X_ARM_STOW.FCStd',
         'forward': 'x-arm/MOR-X_ARM_FORWARD.FCStd', 'lateral': 'x-arm/MOR-X_ARM_LATERAL.FCStd'}
POSITIONS = ('FrontLeft', 'FrontRight', 'RearLeft', 'RearRight')


def shapes(doc):
    result = {}
    for obj in doc.Objects:
        if not hasattr(obj, 'AnalysisRole'):
            continue
        shape = obj.Shape.copy()
        shape.Placement = obj.getGlobalPlacement().multiply(obj.Placement.inverse()).multiply(shape.Placement)
        result[obj.Name] = (obj, shape)
    return result


def bbox(shapes_):
    if not shapes_:
        return []
    bounds = App.BoundBox()
    for sh in shapes_:
        bounds.add(sh.optimalBoundingBox(False, False))
    return [round(number, 3) for number in (bounds.XMin, bounds.XMax, bounds.YMin, bounds.YMax, bounds.ZMin, bounds.ZMax)]


def bboverlap(a, b):
    return min(min(getattr(a, ax + 'Max'), getattr(b, ax + 'Max')) - max(getattr(a, ax + 'Min'), getattr(b, ax + 'Min'))
               for ax in 'XYZ') > .0001


def clash(data, pair_allowed):
    result, errors = [], []
    cached = [(name, obj, s, s.BoundBox) for name, (obj, s) in data.items()]
    for (na, oa, a, ba), (nb, ob, b, bb) in combinations(cached, 2):
        if bboverlap(ba, bb) and pair_allowed(oa, ob):
            try:
                volume = a.common(b).Volume
            except Exception as ex:
                errors.append([na, nb, str(ex)])
                continue
            if volume > VOLUME_TOL:
                result.append([na, nb, round(volume, 3)])
    return result, errors


def physical(o):
    return o.AnalysisRole != 'reference'


def rover_pair(a, b):
    first, second = a.AnalysisRole, b.AnalysisRole
    if not physical(a) or not physical(b):
        return False
    if first == second and first in ('arm', 'driver_A', 'driver_B'):
        return False  # use supplier geometry as delivered, audit arm self-interference separately
    return True


def solid_center(shape):
    return sum((s.CenterOfMass * s.Volume for s in shape.Solids), V()) / shape.Volume


def cg(data, payload):
    mass = 0.0
    moment = V()
    for o, sh in data.values():
        if physical(o) and o.EstimatedMassKg > 0:
            mass += o.EstimatedMassKg
            # FreeCAD's solid centre of mass is volume weighted; explicit aggregate for vendor compounds.
            c = solid_center(sh)
            moment += o.EstimatedMassKg * c
    if payload:
        tool = data['XA_QuickChangeGripperPalm'][0].getGlobalPlacement()
        original_tool_local = V(50, 0, 0)
        moment += payload * tool.multVec(original_tool_local)
        mass += payload
    return mass, moment / mass


def support_margin(c, points):
    # Counterclockwise polygon, positive distances inside edges.
    values = []
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        dx, dy = x2 - x1, y2 - y1
        values.append((dx * (c.y - y1) - dy * (c.x - x1)) / (dx * dx + dy * dy) ** .5)
    return min(values)


def pose_audit(kind, filename, original_path):
    doc = App.openDocument(str(ROOT / 'freecad' / filename))
    try:
        doc.recompute()
        data = shapes(doc)
        invalid = [name for name, (_, sh) in data.items() if sh.isNull() or not sh.isValid() or not sh.Solids]
        disconnected = [name for name, (_, sh) in data.items() if len(sh.Solids) > 1]
        bounds = bbox([s for o, s in data.values() if physical(o)])
        x = D['wheel_station_x']
        y = D['frame_xy'][1] / 2 + D['wheel_inner_gap'] + S['wheel_width'] / 2
        points = [(-x, -y), (x, -y), (x, y), (-x, y)]
        extension = kind in ('forward', 'lateral')
        load = U['arm_bench_payload_kg'] if extension else 0.0
        mass, center = cg(data, load)
        margin = support_margin(center, points)
        pads = [(data[f'FootPad{side}'][1].BoundBox.Center.x, data[f'FootPad{side}'][1].BoundBox.Center.y) for side in ('R', 'L')]
        support = points[:2] + pads + points[2:] if extension else points
        sh = {name: s for name, (o, s) in data.items() if physical(o) and not name.startswith(('Hub', 'Roller'))}
        outside = {name: (o, s) for name, (o, s) in data.items() if physical(o)}
        collisions, errors = clash(outside, rover_pair if kind == 'home' else
                                   lambda a, b: rover_pair(a, b) and ('arm' in (a.AnalysisRole, b.AnalysisRole) or a.Name.startswith('Foot') or b.Name.startswith('Foot')))
        # Arm internals reuse existing designs, so list intersecting solids for review without changing Rev A.
        arm_internal, arm_errors = clash({k: v for k, v in data.items() if v[0].AnalysisRole == 'arm'},
                                         lambda a, b: not (a.MaterialSpec == 'Cable reference' or b.MaterialSpec == 'Cable reference'))
        result = {'solids_checked': len(data), 'invalid': invalid, 'multi_solid_parts': disconnected, 'bounds_min_max_xyz_mm': bounds,
                  'mass_kg': round(mass, 4), 'payload_kg': load, 'cg_mm': [round(float(v), 3) for v in center],
                  'wheel_only_static_margin_mm': round(margin, 3),
                  'foot_assisted_static_margin_mm': round(support_margin(center, support), 3) if extension else None,
                  'geometric_first_tip_angle_deg': round(degrees(atan2(margin, center.z)), 2),
                  'front_edge_margin_mm': round(x - center.x, 2), 'left_edge_margin_mm': round(y - center.y, 2),
                  'interference_mm3': collisions, 'errors': errors, 'arm_internal_overlaps_mm3': arm_internal, 'arm_errors': arm_errors,
                  'nonrolling_ground_clearance_mm': round(min(s.BoundBox.ZMin for s in sh.values()), 3)}
        if kind == 'home':
            result.update(master_interfaces(doc, data, original_path))
        return result
    finally:
        App.closeDocument(doc.Name)


def master_interfaces(doc, data, original_path):
    def sh(name):
        return data[name][1]

    def common(a, b):
        return round(sh(a).common(sh(b)).Volume, 6)

    wheel = {}
    rail_names = ['SideRailRight', 'SideRailLeft'] + [f'Crossmember{i}' for i in range(1, 5)]
    for p in POSITIONS:
        hub = sh(f'Hub{p}')
        rollers = [(doc.getObject(f'Roller{p}{i}'), sh(f'Roller{p}{i}')) for i in range(1, 1 + S['wheel_rollers'])]
        axle_z = S['wheel_diameter'] / 2
        slope = doc.getObject('Wheel' + p).getParentGeoFeatureGroup().TopRollerSlope
        top_ax = max(rollers, key=lambda item: item[1].optimalBoundingBox().Center.z)[0].RollerAxis
        shaft, coupler = sh(f'Shaft{p}'), sh(f'Coupler{p}')
        shb, cb = shaft.BoundBox, coupler.BoundBox
        rolling_floor_z = min(s.optimalBoundingBox(False, False).ZMin for _, s in rollers)
        side = 1 if 'Left' in p else -1
        wheel_x = D['wheel_station_x'] if 'Front' in p else -D['wheel_station_x']
        bit = Part.makeCylinder(R['setscrew_tool_bit_radius_mm'], 42, V(wheel_x, side * R['provisional_setscrew_abs_y'], axle_z + U['coupler_collar_od']/2))
        bit_hits = [name for name, (o, s) in data.items() if physical(o) and bboverlap(bit.BoundBox, s.BoundBox) and bit.common(s).Volume > VOLUME_TOL]
        wheel[p] = {'roller_count': len(rollers), 'top_slope': slope,
                    'top_axis_xyz': [round(v, 4) for v in top_ax],
                    'straight_sweep_d_mm': round(2 * (axle_z - rolling_floor_z), 3),
                    'width_mm': round(hub.BoundBox.YLength, 3),
                    'floor_z_mm': round(rolling_floor_z, 4),
                    'axial_frame_gap_mm': round(hub.distToShape(sh('SideRailLeft' if 'Left' in p else 'SideRailRight'))[0], 3),
                    'shaft_engagement_mm': round(min(shb.YMax, cb.YMax) - max(shb.YMin, cb.YMin), 3),
                    'shaft_coupler_interference_mm3': common(f'Shaft{p}', f'Coupler{p}'),
                    'shaft_bracket_interference_mm3': common(f'Shaft{p}', f'MotorBracket{p}'),
                    'coupler_hub_interference_mm3': common(f'Coupler{p}', f'Hub{p}'),
                    'provisional_setscrew_y_mm': side * R['provisional_setscrew_abs_y'], 'tool_approach_clashes': bit_hits,
                    'bearing_face_to_wheel_midplane_mm': abs(hub.BoundBox.Center.y - side*(D['frame_xy'][1]/2-D['motor_face_offset_from_outer_rail']))}
    a = sh('XA_BasePlate')
    b = sh('ArmBridge')
    holes, wrench_hits = [], []
    ax, ay = D['arm_mount_xy']
    bx, by = S['arm_cad_mount_pitch_xy']
    for x in (-bx / 2, bx / 2):
        for y in (-by / 2, by / 2):
            gauge = Part.makeCylinder(2.0, 13, V(ax + x, ay + y, b.BoundBox.ZMin - 1))
            holes.append(round(a.common(gauge).Volume + b.common(gauge).Volume, 5))
            tool = Part.makeCylinder(4.5, 6, V(ax + x, ay + y, b.BoundBox.ZMin - 6))
            wrench_hits.append([n for n in rail_names if tool.common(sh(n)).Volume > VOLUME_TOL])
    original = App.openDocument(str(original_path))
    mismatched = []
    try:
        for o in original.Objects:
            if not hasattr(o, 'Shape') or o.Shape.isNull() or 'XA_' + o.Name in CORRECTED:
                continue
            imported = sh('XA_' + o.Name).copy()
            imported.Placement = doc.XArm.Placement.inverse().multiply(imported.Placement)
            if abs(imported.Volume - o.Shape.Volume) > 1e-5 or max(abs(u - v) for u, v in zip(bbox([o.Shape]), bbox([imported]))) > .002:
                mismatched.append(o.Name)
    finally:
        App.closeDocument(original.Name)
    service_hits, service_errors = clash(data, lambda a, b: (
        a.Name.startswith('DriverCable') and physical(b) and not b.AnalysisRole.startswith('driver') or
        b.Name.startswith('DriverCable') and physical(a) and not a.AnalysisRole.startswith('driver')))
    motor_pattern_gauge = []
    for pos in POSITIONS:
        side = 1 if 'Left' in pos else -1
        xx = D['wheel_station_x'] if 'Front' in pos else -D['wheel_station_x']
        yy = side * (D['frame_xy'][1] / 2 - D['motor_face_offset_from_outer_rail'])
        for off in (-.5, .5):
            gauge = Part.makeCylinder(1.5, D['motor_plate_t'] + 2, V(xx + off * U['motor_nominal_front_hole_pitch'], yy - side, S['wheel_diameter'] / 2), V(0, side, 0))
            motor_pattern_gauge.append(round(sh('MotorBracket' + pos).common(gauge).Volume, 6))
    refs = {k: bbox([v[1]]) for k, v in data.items() if v[0].AnalysisRole == 'reference'}
    regulator = sh('ArmRegulatorKeepout')
    regulator_hits = [name for name, (o, s) in data.items() if name != 'ArmRegulatorKeepout' and
                      bboverlap(regulator.BoundBox, s.BoundBox) and regulator.common(s).Volume > VOLUME_TOL]
    return {'frame_bounds_mm': bbox([sh(n) for n in rail_names]), 'wheels': wheel,
            'arm_base_mm': [round(v, 3) for v in (a.BoundBox.XLength, a.BoundBox.YLength, a.BoundBox.ZLength)],
            'arm_source_shape_count': sum(name.startswith('XA_') for name in data),
            'arm_m4_pattern_gauge_interference_mm3': holes, 'arm_mismatched_original_parts': mismatched,
            'arm_intentional_rev_b_replacements': list(CORRECTED), 'arm_bridge_socket_clashes_by_hole': wrench_hits,
            'arm_regulator_reference_clashes': regulator_hits,
            'motor_nominal_pattern_gauge_interference_mm3': motor_pattern_gauge,
            'battery_stack_air_gap_mm': round(sh('ElectronicsDeck').BoundBox.ZMin - max(sh(n).BoundBox.ZMax for n in ('BatteryPack', 'Strap1', 'Strap2')), 3),
            'driver_service_clashes': service_hits, 'driver_service_errors': service_errors, 'reference_bounds_mm': refs,
            'trade_study_basis': {'net_bridge_area_mm2': b.Volume / D['arm_bridge_t'], 'bridge_cg_x_mm': solid_center(b).x,
                                  'cover_mass_kg': doc.ElectronicsCover.EstimatedMassKg,
                                  'cover_cg_x_mm': solid_center(sh('ElectronicsCover')).x}}


def wearables_audit():
    results = {}
    for side in ('Left', 'Right'):
        doc = App.openDocument(str(ROOT / f'freecad/wearable_controllers/{side}_Controller.FCStd'))
        contents = shapes(doc)
        clashes, errors = clash(contents, lambda a, b: True)
        results[side] = {'bounds_mm': bbox([s for _, s in contents.values()]), 'clashes': clashes, 'errors': errors}
        App.closeDocument(doc.Name)
    return results


def available_torque(mass):
    slope = radians(U['grade_deg'])
    radius = S['wheel_diameter'] / 2000
    traction = U['traction_efficiency'] * U['mecanum_force_factor']
    force = mass * (U['acceleration_m_s2'] + 9.80665 * (sin(slope) + U['rolling_resistance'] * cos(slope)))
    return {'mode_kg': round(mass, 4), 'force_n': round(force, 4), 'required_per_wheel_nm': round(force * radius / (4 * traction), 4),
            'required_per_wheel_with_1_5_margin_nm': round(1.5 * force * radius / (4 * traction), 4),
            'at_60rpm_ideal_wheel_edge_m_s': round(2 * 3.14159265 * radius, 4)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--arm-source', type=Path)
    original = original_arm_source(parser.parse_args().arm_source)
    ANALYSIS.mkdir(exist_ok=True)
    result = {}
    for name, filename in POSES.items():
        print(f'Validating {name}', flush=True)
        result[name] = pose_audit(name, filename, original)
    result['wearables'] = wearables_audit()
    result['drive_torque'] = available_torque(max(item['mass_kg'] for item in result.values() if 'mass_kg' in item))
    result['step_round_trip'] = {}
    for path in sorted((ROOT / 'exports/step').glob('*.step')):
        shape = Part.read(str(path))
        result['step_round_trip'][path.name] = {'solids': len(shape.Solids), 'bounds_mm': bbox([shape]),
                                               'invalid_solid_count': sum(not s.isValid() for s in shape.Solids)}
    result['stl_round_trip'] = {}
    for path in sorted((ROOT / 'exports/stl').glob('*.stl')):
        m = Mesh.Mesh(str(path))
        result['stl_round_trip'][path.name] = {'facets': m.CountFacets, 'closed_solid': m.isSolid()}
    (ANALYSIS / 'validation.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    for name, row in result.items():
        if 'mass_kg' in row:
            print(name, row['bounds_min_max_xyz_mm'], f'{row["mass_kg"]} kg', 'clashes', row['interference_mm3'], flush=True)
    print('Wearables', result['wearables'], flush=True)


if __name__ == '__main__':
    main()
