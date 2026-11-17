"""Generate MOR-X using the FreeCAD 1.1 Python executable on Windows.

Native primitive dimensions and assembly placements are editable in FreeCAD.
Edit parameters.json and rebuild for features made from profiled/boolean solids.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import FreeCAD as App
import Import
import Mesh
import Part
from FreeCAD import Vector as V

ROOT = Path(__file__).resolve().parents[1]
P = json.loads((ROOT / 'source/parameters.json').read_text(encoding='utf-8'))
D, S, U, PROV = (P[key] for key in ('design', 'source_verified', 'assumptions', 'provenance'))
IDENTITY = App.Rotation()
COLORS = {
    'rail': (.42, .52, .59), 'aluminium': (.64, .72, .77), 'dark': (.15, .21, .25),
    'orange': (.95, .38, .10), 'foot': (.80, .28, .08), 'rubber': (.14, .17, .19),
    'steel': (.70, .74, .75), 'pcb': (.10, .46, .33), 'blue': (.15, .38, .57),
    'wire': (.94, .66, .17), 'red': (.81, .18, .19), 'arm': (.12, .61, .64),
    'ghost': (.73, .41, .19), 'black': (.10, .13, .15),
}
DENSITY = {'Aluminium': 2.70e-6, 'PETG': 1.27e-6, 'Steel': 7.85e-6}


def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, V(x, y, z))


def cyl(r, length, x, y, z, axis=(0, 0, 1)):
    return Part.makeCylinder(r, length, V(x, y, z), V(*axis))


def fuse(shapes):
    return shapes[0].multiFuse(shapes[1:]).removeSplitter()


def drilled_plate(x, y, z, dx, dy, dz, holes):
    blank = box(x, y, z, dx, dy, dz)
    tools = [cyl(d / 2, dz + 2, hx, hy, z - 1) for hx, hy, d in holes]
    return blank.cut(tools).removeSplitter() if tools else blank


def rail_shape(length, section):
    half = section / 2
    stock = box(0, -half, -half, length, section, section)
    slots = [box(-1, -2.9, half - 4.0, length + 2, 5.8, 5),
             box(-1, -4.1, half - 4.8, length + 2, 8.2, 3.0)]
    cuts = [cyl(2.2, length + 2, -1, 0, 0, (1, 0, 0))]
    for theta in (0, 90, 180, 270):
        for slot in slots:
            copy = slot.copy()
            copy.rotate(V(), V(1, 0, 0), theta)
            cuts.append(copy)
    return stock.cut(cuts).removeSplitter()


def hex_prism(af, length, x, y, z, side):
    r = af / math.sqrt(3)
    points = [V(x + r * math.cos(math.radians(i * 60)), y, z + r * math.sin(math.radians(i * 60)))
              for i in range(6)]
    return Part.Face(Part.makePolygon(points + points[:1])).extrude(V(0, side * length, 0))


def roller_profile(half_length, radii):
    sections = [Part.Wire([Part.makeCircle(radius, V(t, 0, 0), V(1, 0, 0))])
                for t, radius in zip((-half_length, -half_length * .65, 0, half_length * .65, half_length), radii)]
    return Part.makeLoft(sections, True)


def placement(x=0, y=0, z=0, pitch=0, yaw=0):
    return App.Placement(V(x, y, z), App.Rotation(V(0, 0, 1), yaw).multiply(App.Rotation(V(0, 1, 0), -pitch)))


class Model:
    def __init__(self, name, label):
        self.doc = App.newDocument(name)
        self.doc.Label = label
        self.custom = []
        self.groups = {}

    def group(self, name, label, parent=None):
        g = self.doc.addObject('App::Part', name)
        g.Label = label
        if parent is not None:
            parent.addObject(g)
        self.groups[name] = g
        return g

    def tag(self, obj, parent, label, mat, color, note, mass, role, custom, dims):
        parent.addObject(obj)
        obj.Label = label
        for key, value in [('MaterialSpec', mat), ('ReferenceStatus', note), ('DrawingDimensions', dims),
                           ('AnalysisRole', role), ('DisplayRGB', ','.join(str(v) for v in COLORS[color]))]:
            obj.addProperty('App::PropertyString', key, 'MOR-X')
            setattr(obj, key, value)
        obj.addProperty('App::PropertyFloat', 'EstimatedMassKg', 'MOR-X')
        obj.EstimatedMassKg = mass if mass is not None else obj.Shape.Volume * DENSITY.get(mat, 0.0)
        if custom:
            self.custom.append((obj, custom))
        return obj

    def part(self, parent, name, label, shape, mat, color, note='', mass=None, role='physical', custom='', dims=''):
        obj = self.doc.addObject('Part::Feature', name)
        obj.Shape = shape
        return self.tag(obj, parent, label, mat, color, note, mass, role, custom, dims)

    def block(self, parent, name, label, xyz, dims, mat, color, note='', mass=None, role='physical'):
        obj = self.doc.addObject('Part::Box', name)
        obj.Length, obj.Width, obj.Height = dims
        obj.Placement.Base = V(*xyz)
        obj.Placement = placement(*xyz)
        obj.recompute()
        return self.tag(obj, parent, label, mat, color, note, mass, role, '', ' × '.join(map(str, dims)))


def frame(model):
    f = model.group('Frame', '01 · 2020 frame and decks')
    L, W = D['frame_xy']
    rail = P['specified']['rail_section']
    z0 = D['rail_bottom_z']
    top = z0 + rail
    yz = W / 2 - rail / 2
    for side, lbl in ((-1, 'Right'), (1, 'Left')):
        shape = rail_shape(L, rail)
        shape.translate(V(-L / 2, side * yz, z0 + rail / 2))
        model.part(f, f'SideRail{lbl}', f'{lbl} 2020 longitudinal rail · {L:g}', shape,
                   'Aluminium', 'rail', U['rail_profile'], dims=f'{L} × {rail} × {rail}')
    for i, x in enumerate(D['crossmember_x'], 1):
        shape = rail_shape(W - 2 * rail, rail)
        shape.rotate(V(), V(0, 0, 1), 90)
        shape.translate(V(x, -W / 2 + rail, z0 + rail / 2))
        model.part(f, f'Crossmember{i}', f'Crossmember {i} · {W - 2 * rail:g}', shape,
                   'Aluminium', 'rail', U['rail_profile'], dims=f'{W - 2 * rail} × {rail} × {rail}')
        ix = 1 if x < 0 else -1
        for side, lbl in ((-1, 'R'), (1, 'L')):
            y = side * (W / 2 - rail)
            start = x + ix * rail / 2
            sx = start if ix > 0 else start - 20
            sy = y - 20 if side > 0 else y
            wall_y = y - 3 if side > 0 else y
            wall_x = start if ix > 0 else start - 3
            angle = fuse([box(sx, wall_y, z0 + 2, 20, 3, 16), box(wall_x, sy, z0 + 2, 3, 20, 16)])
            angle = angle.cut([cyl(2.65, 5, start + ix * 12, wall_y - 1, z0 + 10, (0, 1, 0)),
                               cyl(2.65, 5, wall_x - 1, y - side * 12, z0 + 10, (1, 0, 0))])
            model.part(f, f'Angle{i}{lbl}', f'2020 corner angle {i}{lbl}', angle, 'Aluminium', 'dark',
                       'Commercial 20-series bracket envelope. Check screw access and purchased bracket.', dims='20 × 20 × 16, two Ø5.3')

    holes = [(x, y, 5.5) for x in (-54, 54) for y in (-75, 75)]
    tray_holes = [(x, y, 3.3) for x in (-51, 51) for y in (-21, 21)]
    lower = drilled_plate(-60, -92, z0 - D['deck_t'], 120, 184, D['deck_t'], holes + tray_holes)
    model.part(f, 'LowerDeck', 'Battery skid deck · aluminium', lower, 'Aluminium', 'aluminium',
               custom='lower_deck', dims='120 × 184 × 2; 4 × Ø5.5 at ±54, ±75; 4 × Ø3.3 at ±51, ±21')
    for side, lbl in ((-1, 'R'), (1, 'L')):
        xs = -81 if side < 0 else 49
        hs = [(side * x, y, 5.5) for x in (54, 65) for y in (-75, 75)]
        s = drilled_plate(xs, -85, z0 - 5, 32, 170, 3, hs)
        s = s.cut([box(xs - 1, -86, z0 - 3, 13, 172, 2) if side < 0 else box(69, -86, z0 - 3, 13, 172, 2)])
        # Plate is below the skid. Spacers bridge to crossmember underside.
        model.part(f, f'SkidTie{lbl}', f'Skid tie strap {lbl}', s, 'Aluminium', 'dark', custom='skid_tie',
                   dims='32 × 170 × 3; 4 × Ø5.5, face relief 1 deep')
        for i, y in enumerate((-75, 75), 1):
            spacer = cyl(4.9, 2, side * 65, y, z0 - 2).cut(cyl(2.75, 3, side * 65, y, z0 - 2.5))
            model.part(f, f'SkidSpacer{lbl}{i}', 'Skid tie spacer · M5', spacer, 'Aluminium', 'steel')

    tabs = [(x, y, 5.5) for x in (-44, 42) for y in (-130, 130)]
    dz = D['electronics_deck_standoff']
    driver_tabs = [(x0 + x, y0 + y, 3.3) for x0, y0 in DRIVER_XY.values() for x, y in DRIVER_HOLES_XY]
    deck = drilled_plate(-55, -138, top + dz, 107, 276, D['deck_t'], tabs + driver_tabs + [(-22, 123, 3.3), (16, 123, 3.3), (-3, 125, 16)])
    model.part(f, 'ElectronicsDeck', 'Electronics deck · aluminium', deck, 'Aluminium', 'aluminium',
               custom='electronics_deck', dims='107 × 276 × 2; rail, driver and cutoff drilling in hole table')
    for i, (x, y, _) in enumerate(tabs, 1):
        spacer = cyl(6, dz, x, y, top).cut(cyl(2.75, dz + 2, x, y, top - 1))
        model.part(f, f'ElectronicsStandoff{i}', 'Electronics deck standoff · M5', spacer, 'Aluminium', 'steel')

    return top


def drive(model):
    drive_group = model.group('Drivetrain', '02 · Four independent mecanum drives')
    R, width = S['wheel_diameter'] / 2, S['wheel_width']
    track_edge = D['frame_xy'][1] / 2
    wheel_in = track_edge + D['wheel_inner_gap']
    yc = wheel_in + width / 2
    face = track_edge - D['motor_face_offset_from_outer_rail']
    t = D['motor_plate_t']
    zbase = D['rail_bottom_z']
    shaft_r = P['specified']['coupler_nominal_shaft'] / 2
    # At theta=180 the middle of a roller makes nominal contact with the floor.
    roller_center = R - 11
    raw_roller = roller_profile(18.3, (2.2, 7.7, 11.0, 7.7, 2.2))
    for front, prefix in ((1, 'Front'), (-1, 'Rear')):
        for side, side_name in ((1, 'Left'), (-1, 'Right')):
            suffix = prefix + side_name
            g = model.group(suffix, f'{prefix} {side_name.lower()} drive', drive_group)
            x = front * D['wheel_station_x']
            locy = side * face
            # The signs describe CAD roller slopes in the top view, independent of supplier L/R naming.
            hand = front * side
            g.addProperty('App::PropertyInteger', 'TopRollerSlope', 'MOR-X')
            g.TopRollerSlope = hand
            mount_y = min(locy, side * (face + t))
            flange = fuse([box(x - 20, mount_y, R - 19, 40, t, zbase - 3 - (R - 19)),
                           box(x - 20, locy - 11 if side > 0 else locy - t, zbase - 3, 40, t + 11, 3)])
            flange = flange.cut([cyl(U['motor_nose_d'] / 2 + .5, t + 2, x, mount_y - 1, R, (0, 1, 0))] +
                                 [cyl(U['motor_hole_d'] / 2, t + 2, x + k * U['motor_nominal_front_hole_pitch'] / 2,
                                      mount_y - 1, R, (0, 1, 0)) for k in (-1, 1)] +
                                 [cyl(2.75, 5, x + k * 12, side * (track_edge - 10), zbase - 4) for k in (-1, 1)])
            model.part(g, f'MotorBracket{suffix}', 'Bent aluminium motor bracket', flange, 'Aluminium', 'orange',
                       'Interface drilling provisional. Check actual face datum, bearing/nose, hole pattern and bend allowance.',
                       custom='motor_bracket', dims='40 wide × 37 high; 3 thick; 14 flange; motor Ø9 and 2 × Ø3.3; rail 2 × Ø5.5')
            can = cyl(U['motor_body_d'] / 2, U['motor_body_length'], x, locy, R, (0, -side, 0))
            model.part(g, f'Motor{suffix}', '25GA-370 gearmotor envelope · 12 V, 60 rpm', can, 'Purchased motor assembly', 'steel',
                       'MEASUREMENT_REQUIRED: body length, mounting holes, torque-current-speed curve and radial shaft rating.', mass=U['motor_mass_kg_each'] - .007)
            encoder_y = locy - side * U['motor_body_length']
            endcap = cyl(11, U['encoder_added_length'], x, encoder_y, R, (0, -side, 0))
            model.part(g, f'Encoder{suffix}', 'Encoder and cap envelope', endcap, 'PCB and polymer', 'blue',
                       'Connector axis and pigtail space are provisional.', mass=.007)
            span = U['motor_shaft_projection']
            shaft = cyl(shaft_r, span, x, locy, R, (0, side, 0))
            shaft = shaft.cut(box(x - 3, min(locy, locy + side * span) - 1, R + U['motor_shaft_flat_from_center'], 6, span + 2, 3))
            model.part(g, f'Shaft{suffix}', 'Nominal Ø4 D shaft', shaft, 'Steel', 'steel',
                       'Actual stickout, flat depth, usable length and gearbox bearing support must be checked.', mass=0.0)
            seat = U['coupler_seat_depth']
            entry = face + t + 1
            collar = cyl(U['coupler_collar_od'] / 2, wheel_in - entry, x, side * entry, R, (0, side, 0))
            hex_body = hex_prism(U['coupler_hex_af'], seat, x, side * wheel_in, R, side)
            coupler_cut = cyl(shaft_r, wheel_in + seat - entry + 2, x, side * (entry - 1), R, (0, side, 0))
            model.part(g, f'Coupler{suffix}', '4 mm hex-coupler interface envelope', fuse([collar, hex_body]).cut(coupler_cut),
                       'Aluminium', 'orange', 'Nominal CAD fit only. Hex, bore tolerance and setscrew engagement require purchased coupler.',
                       dims=f'Ø{2 * shaft_r:g} bore, hex AF {U["coupler_hex_af"]}, seat {seat:g}')

            wheel = model.group(f'Wheel{suffix}', f'Ø96 × 45 wheel · top slope {hand:+}', g)
            hub_pieces = [cyl(14, width, x, side * wheel_in, R, (0, side, 0)),
                          cyl(31, 3, x, side * wheel_in, R, (0, side, 0)),
                          cyl(31, 3, x, side * (wheel_in + width - 3), R, (0, side, 0))]
            hub = fuse(hub_pieces)
            bore = cyl(S['wheel_hub_bore_advertised'] / 2, width + 2, x, side * (wheel_in - 1), R, (0, side, 0))
            socket = hex_prism(U['coupler_hex_af'] + .20, seat + .30, x, side * wheel_in, R, side)
            vents = [cyl(4.2, width + 2, x + 22 * math.cos(a), side * (wheel_in - 1), R + 22 * math.sin(a), (0, side, 0))
                     for a in (i * math.tau / 6 for i in range(6))]
            hub = hub.cut([bore, socket] + vents).removeSplitter()
            model.part(wheel, f'Hub{suffix}', 'Mecanum hub and cheeks · envelope', hub, 'Purchased wheel composition', 'dark',
                       'Illustrative internal cheeks and hex pocket. Caliper verification required.', mass=U['wheel_mass_kg_each'] * .44)
            wheel_limit = cyl(R, width, x, side * wheel_in, R, (0, side, 0))
            for i in range(S['wheel_rollers']):
                a = math.pi + math.tau * i / S['wheel_rollers']
                radial = V(math.sin(a), 0, math.cos(a))
                tangent = V(math.cos(a), 0, -math.sin(a))
                axis = tangent + V(0, hand, 0)
                roller = raw_roller.copy()
                roller.Placement = App.Placement(V(x, side * yc, R) + radial * roller_center, App.Rotation(V(1, 0, 0), axis))
                roller = roller.common(wheel_limit)
                r = model.part(wheel, f'Roller{suffix}{i + 1}', f'Roller {i + 1} · 45°', roller, 'Purchased elastomer roller', 'rubber',
                               'Simplified roller surfaces clipped to catalog swept envelope.', mass=U['wheel_mass_kg_each'] * .56 / S['wheel_rollers'])
                r.addProperty('App::PropertyVector', 'RollerAxis', 'MOR-X')
                r.RollerAxis = axis.normalize()
    return drive_group


DRIVER_XY = {'A': (-29, 38), 'B': (-29, -68)}
DRIVER_HOLES_XY = ((3, 3), (40, 3), (3, 32), (40, 31.905))


def electronics(model, top):
    g = model.group('Electronics', '03 · Power, control and service')
    bay = model.group('ElectronicsBay', 'Deck electronics', g)
    service = model.group('Service', 'Cable and tool access volumes', g)
    h = top + D['electronics_deck_standoff'] + D['deck_t']
    step = ROOT / 'source/vendor/MD-10116.step'
    driver = Part.read(str(step))
    bounds = driver.BoundBox
    for tag, xy in DRIVER_XY.items():
        shift = V(xy[0] - bounds.XMin, xy[1] - bounds.YMin, h + 4 - bounds.ZMin)
        board = driver.Solids[0].copy()
        assert abs(board.BoundBox.XLength - 43) < .01 and abs(board.BoundBox.YLength - 35) < .01
        group = model.group(f'DRV{tag}', f'Vikram-453R6D {tag} · supplier STEP', bay)
        for i, solid in enumerate(driver.Solids):
            shape = solid.copy()
            shape.translate(shift)
            color = 'pcb' if i == 0 else ('blue' if shape.BoundBox.ZLength >= 8 else 'steel')
            model.part(group, f'DRV{tag}_{i:02}', '43 × 35 PCB substrate' if i == 0 else f'Supplier component {i:02}',
                       shape, '7Semi supplier component', color,
                       'Authentic MD-10116 geometry. Catalog height 14.35 mm, STEP height 13.741 mm.',
                       mass=U['driver_mass_kg_each'] if i == 0 else 0, role=f'driver_{tag}')
        stand_height = board.BoundBox.ZMin + shift.z - h
        for j, (xs, ys) in enumerate(DRIVER_HOLES_XY, 1):
            xx, yy = xy[0] + xs, xy[1] + ys
            spacer = cyl(3, stand_height, xx, yy, h).cut(cyl(1.65, stand_height + 2, xx, yy, h - 1))
            model.part(group, f'DrvStandoff{tag}{j}', 'Insulated PCB standoff · M3', spacer, 'Nylon', 'dark',
                       'Center derived from supplier STEP hole. Verify actual board and off-the-shelf standoff height.', mass=.001)
        model.block(service, f'DriverCable{tag}', f'Driver {tag} connector and service envelope', (xy[0] + 1, xy[1] + 25, h + 7),
                    (40, 24, 14), 'Clearance volume', 'wire', 'Overlap with plug origin permitted. Actual cable exits require confirmation.', role='reference')

    envelopes = [('ESP32', 'ESP32 · 38-pin envelope', (-43, -18), .013),
                 ('IMU', 'MPU6050 envelope', (20, -26), .003),
                 ('Buck', 'LM2596 buck module envelope', (-43, 13), .015),
                 ('Monitor', 'Battery monitor envelope', (16, 11), .005),
                 ('Fuse', 'Fused distribution envelope', (-37, -102), .018),
                 ('XT60', 'XT60 mated connector envelope', (22, -86), .010)]
    for key, name, point, mass in envelopes:
        model.block(bay, key, name, (*point, h), U['electronics_xyz_mm'][key], 'Mixed PCB / housing', 'pcb' if key != 'XT60' else 'wire',
                    'MEASUREMENT_REQUIRED: exact vendor variant, mount holes and connector access.', mass=mass)
    enclosure_bottom = h
    sides = fuse([box(-53, -111, enclosure_bottom, 3, 222, 30), box(46, -111, enclosure_bottom, 3, 222, 30),
                  box(-50, -111, enclosure_bottom + 19, 96, 3, 11), box(-50, 108, enclosure_bottom + 19, 96, 3, 11)])
    # Low wire windows in fore/aft sidewalls, separated from the upper mounting strip.
    for x in (-54, 45):
        for y in (-90, 71):
            sides = sides.cut(box(x, y, h + 4, 5, 20, 13))
    model.part(bay, 'ElectronicsGuard', 'PETG electronics side guards', sides, 'PETG', 'dark',
               custom='electronics_guard', dims='102 × 222 × 30, wall 3, four 20 × 13 cable windows')
    roof_holes = [(x, y, 3.3) for x in (-51.5, 47.5) for y in (-96, 96)]
    cover = drilled_plate(-54, -112, h + 30, 104, 224, 3, roof_holes)
    vent_blanks = [box(-33 + 9 * i, y, h + 29, 4, 24, 5) for i in range(8) for y in (-66, 40)]
    cover = cover.cut(vent_blanks)
    model.part(bay, 'ElectronicsCover', 'Removable vented top cover', cover, 'PETG', 'dark',
               'Removable cover. M3 clip/captive nut choice and retention coupon pending.', custom='electronics_cover',
               dims='104 × 224 × 3; 4 × Ø3.3; 16 vents 4 × 24')

    # Cutoff sits outside the lid, on a mechanically supported top-deck zone.
    panel = drilled_plate(-28, 113, h, 50, 24, 2, [(-22, 123, 3.3), (16, 123, 3.3), (-3, 125, 16)])
    model.part(g, 'CutoffPlate', 'Cutoff interface plate · provisional Ø16', panel, 'Aluminium', 'orange',
               'Switch model and rated DC breaking capacity TBD, bolt down after selection.', custom='cutoff_plate', dims='50 × 24 × 2; Ø16; 2 × Ø3.3')
    model.part(g, 'CutoffButton', 'Physical actuator cutoff · envelope', cyl(9, 13, -3, 125, h + 2), 'Mixed switch housing', 'red',
               'MEASUREMENT_REQUIRED: physical actuator cutoff selection and rear wiring.', mass=.030)

    battery = model.group('BatteryBay', 'Low removable LiPo battery tray', g)
    bz = D['rail_bottom_z']
    bx, by, bh = D['battery_xyz']
    deck = drilled_plate(-55, -26, bz, 110, 52, 3, [(x, y, 3.3) for x in (-51, 51) for y in (-21, 21)])
    walls = [box(-55, y, bz + 3, 110, 3, 10) for y in (-26, 23)]
    end = box(-55, -23, bz + 3, 2, 46, 10)
    tray = fuse([deck, *walls, end]).cut([box(x, y, bz + 6, 16, 5, 3) for x in (-36, 21) for y in (-27, 22)])
    model.part(battery, 'BatteryTray', 'Open-end battery restraint tray', tray, 'PETG', 'orange',
               'Strap slots; cap cable end and protect pack from sharp edges. Verify real battery dimensions.',
               custom='battery_tray', dims='110 × 52 × 13; four 16 × 3 strap slots; 4 × Ø3.3')
    model.block(battery, 'BatteryPack', '3S 11.1 V 2200 mAh · MEASUREMENT_REQUIRED', (-bx / 2, -by / 2, bz + 3),
                (bx, by, bh), 'Purchased LiPo pack', 'blue', 'Provisional battery and exit-lead orientation.', mass=U['battery_mass_kg'])
    for i, x in enumerate((-31, 24), 1):
        strap_b = bz + 6
        z = bz + 3 + bh
        band = fuse([box(x, -21, z, 13, 42, 1.5), box(x, -21, strap_b, 13, 1.5, z - strap_b),
                     box(x, 19.5, strap_b, 13, 1.5, z - strap_b)])
        model.part(battery, f'Strap{i}', f'Hook-and-loop battery strap {i}', band, 'Nylon fabric', 'wire', mass=.004)
    for sign, suf in ((-1, 'R'), (1, 'L')):
        model.block(service, f'MotorLoom{suf}', f'{suf} loom routing zone', (-147, sign * 112 - 5, h + 2),
                    (294, 10, 12), 'Clearance volume', 'wire', 'Reference corridor. Entry drops, retention and bend radius require bench checks.', role='reference')
    model.block(service, 'BatteryService', 'Battery access from below', (-57, -28, 11), (114, 56, bz - 11),
                'Clearance volume', 'ghost', 'Remove lower skid fasteners to access battery; bench tool clearance not validated.', role='reference')


def arm_frames(q, p):
    yaw, shoulder, elbow, wrist, _ = q
    H, L1, L2 = (p[k] for k in ('shoulder_height_mm', 'upper_mm', 'forearm_mm'))
    e, w = shoulder + elbow, shoulder + elbow + wrist
    ex, ez = L1 * math.cos(math.radians(shoulder)), H + L1 * math.sin(math.radians(shoulder))
    wx, wz = ex + L2 * math.cos(math.radians(e)), ez + L2 * math.sin(math.radians(e))
    yaw_frame = placement(yaw=yaw)
    local = {'base': placement(), 'yaw': placement(), 'shoulder': placement(z=H), 'upper': placement(z=H, pitch=shoulder),
             'elbow': placement(ex, 0, ez, shoulder), 'fore': placement(ex, 0, ez, e),
             'wrist': placement(wx, 0, wz, e), 'tool': placement(wx, 0, wz, w)}
    return {k: yaw_frame.multiply(v) if k != 'base' else v for k, v in local.items()}


def arm_group_name(name):
    if name in {'BasePlate', 'YawServoCradle', 'YawServo', 'YawBearingLower', 'ThrustWasher', 'YawStop1', 'YawStopM1'}:
        return 'base'
    if name in {'YawTurntable', 'ShoulderCheekL', 'ShoulderCheekR', 'CounterbalanceAnchor'}:
        return 'yaw'
    if name in {'ShoulderServo', 'ShoulderBearing'}:
        return 'shoulder'
    if name.startswith('Upper') or name in {'ShoulderHorn', 'ShoulderIdlerPin', 'CounterbalanceMovingTab', 'CableClip0'}:
        return 'upper'
    if name in {'ElbowServo', 'ElbowMountL', 'ElbowMountR', 'ElbowBearing'}:
        return 'elbow'
    if name.startswith('Fore') or name in {'ElbowHorn', 'ElbowIdlerPin', 'CableClip1'}:
        return 'fore'
    if name in {'WristServo', 'WristMountL', 'WristMountR'}:
        return 'wrist'
    return 'tool'


def arm(model, top, pose, source, source_parameters):
    ax, ay = D['arm_mount_xy']
    b0, b1 = D['arm_bridge_x']
    half = D['frame_xy'][1] / 2 - 1
    t = D['arm_bridge_t']
    g = model.group('ArmSupport', '04 · X-ARM mounting bridge and stabilizers')
    pitch = S['arm_cad_mount_pitch_xy']
    mount_holes = [(ax + x * pitch[0] / 2, ay + y * pitch[1] / 2, S['arm_cad_base_hole_diameter'])
                   for x in (-1, 1) for y in (-1, 1)]
    fastener_holes = [(x, y, 5.5) for x in D['crossmember_x'] if b0 + 6 < x < b1 - 6 for y in (-104, -65, 65, 104)]
    bridge = drilled_plate(b0, -half, top, b1 - b0, 2 * half, t, mount_holes + fastener_holes)
    bridge = bridge.cut([box(b0 + 23, y, top - 1, b1 - b0 - 46, 21, t + 2) for y in (-96, 75)])
    model.part(g, 'ArmBridge', '5 mm aluminium X-ARM bridge', bridge, 'Aluminium', 'orange',
               'Reinforcement bridges two 2020 crossmembers. Original CAD hole pitch is provisional in hardware.',
               custom='arm_bridge', dims=f'{b1 - b0} × {2 * half} × {t}; 4 × Ø4.4 on 60 square; 8 × Ø5.5')

    feet = model.group('Feet', 'Front screw-down stabilizers · parked by default', g)
    feet_deployed = pose in ('front', 'lateral')
    x = D['frame_xy'][0] / 2 - 11
    for side, tag in ((-1, 'R'), (1, 'L')):
        fy = side * 104
        cross_x = D['crossmember_x'][-1]
        # Ride above the bridge so the stabilizer load enters its front crossmember.
        plate = drilled_plate(cross_x - 7, fy - 11, top + t, x - cross_x + 18, 22, 4,
                              [(cross_x, fy, 5.5), (x, fy, 8.5)])
        z = 0 if feet_deployed else 52
        model.part(feet, f'FootPlate{tag}', f'Stabilizer support plate {tag}', plate, 'Aluminium', 'aluminium',
                   'Concept mounting plate; nut retention, rail thread engagement and load test pending.',
                   custom='foot_plate', dims='32 × 22 × 4; Ø5.5 and Ø8.5, 14 center distance')
        pad = cyl(10, 5, x, fy, z)
        rod = cyl(4, 104, x, fy, z + 5)
        support = cyl(7, 8, x, fy, top + t + 4).cut(cyl(4.25, 10, x, fy, top + t + 3))
        model.part(feet, f'FootPad{tag}', 'Ø20 urethane foot pad envelope', pad, 'Urethane', 'foot', mass=.006)
        model.part(feet, f'FootRod{tag}', 'M8 screw-down spindle · plain envelope', rod, 'Steel', 'steel',
                   'Concept only; spindle lock and stroke verification required.')
        model.part(feet, f'FootNut{tag}', 'M8 captive sleeve envelope', support, 'Steel', 'dark')

    arm_doc = App.openDocument(str(source))
    ap = json.loads(source_parameters.read_text(encoding='utf-8'))
    home = arm_frames(PROV['arm_original_pose'], ap)
    q = PROV[{'master': 'arm_original_pose', 'stow': 'arm_stow', 'front': 'arm_front_extension', 'lateral': 'arm_lateral_extension',
              'exploded': 'arm_original_pose'}[pose]]
    target = arm_frames(q, ap)
    a = model.group('XArm', '05 · Authentic X-ARM V1 Rev A')
    a.addProperty('App::PropertyString', 'OriginalSHA256', 'Provenance')
    a.OriginalSHA256 = hashlib.sha256(source.read_bytes()).hexdigest()
    a.addProperty('App::PropertyFloatList', 'PoseDegreesYawShoulderElbowWristGrip', 'Kinematics')
    a.PoseDegreesYawShoulderElbowWristGrip = q
    a.addProperty('App::PropertyString', 'Warning', 'Kinematics')
    a.Warning = 'FAIL: Rev A full-reach 50 g shoulder torque screen. Display poses are static.'
    a.Placement = placement(ax, ay, top + t)
    groups = {}
    for key, label in [('base', 'Fixed pedestal'), ('yaw', 'Base yaw'), ('shoulder', 'Shoulder housing'), ('upper', 'Shoulder axis and upper arm'),
                       ('elbow', 'Elbow housing'), ('fore', 'Elbow axis and forearm'), ('wrist', 'Wrist housing'), ('tool', 'Wrist axis and end effector')]:
        g0 = model.group(f'Arm_{key}', label, a)
        g0.Placement = target[key]
        groups[key] = g0
    for o in arm_doc.Objects:
        if not hasattr(o, 'Shape') or o.Shape.isNull():
            continue
        key = arm_group_name(o.Name)
        shape = o.Shape.copy()
        shape.Placement = home[key].inverse().multiply(shape.Placement)
        if 'Servo' in o.Name and o.Name != 'YawServoCradle':
            color, mat, kg = 'dark', 'Servo envelope', .014 if o.Name in ('GripperServo', 'WristServo') else .055
        elif o.Name.startswith(('TendonL', 'TendonR')):
            color, mat, kg = 'wire', 'Cable reference', 0.0
        elif 'Bearing' in o.Name and o.Name != 'YawBearingLower' or 'Pin' in o.Name or 'Horn' in o.Name or o.Name == 'ThrustWasher':
            color, mat, kg = 'steel', 'Mixed purchased hardware', .004
        elif 'Pad' in o.Name:
            color, mat, kg = 'orange', 'Silicone', .002
        else:
            color, mat, kg = 'arm', 'PETG', None
        model.part(groups[key], f'XA_{o.Name}', o.Label, shape, mat, color,
                   f'Existing Rev A part. {getattr(o, "Manufacturing", "")}', mass=kg, role='arm')
    App.closeDocument(arm_doc.Name)
    return mount_holes


def drone(model, top):
    g = model.group('DroneCradle', '06 · Removable FPV storage cradle')
    clearance = D['drone_storage_reservation_xyz']
    l, w = clearance[0] + 15, clearance[1] + 16
    x, y, z = -115.5 - l / 2, -w / 2, top + 13
    holes = [(x0, y0, 5.5) for x0 in D['crossmember_x'] if x + 4 < x0 < x + l - 4 for y0 in (-72, 72)]
    floor = drilled_plate(x, y, z, l, w, 4, holes)
    ribs = [box(x, yy, z + 4, l, 4, 9) for yy in (y, y + w - 4)]
    ribs += [box(xx, y + 4, z + 4, 4, w - 8, 9) for xx in (x, x + l - 4)]
    slots = [box(xx, yy, z - 1, 18, 4, 7) for xx in (x + 15, x + l - 33) for yy in (y + 5, y + w - 9)]
    shape = fuse([floor, *ribs]).cut(slots)
    model.part(g, 'Cradle', 'Detachable PETG tray · storage only', shape, 'PETG', 'dark',
               'MEASUREMENT_REQUIRED for drone footprint, CG, strap locations and folded height.', custom='drone_tray',
               dims=f'{l:g} × {w:g} × 13; floor 4; 4 × Ø5.5; strap slots 18 × 4')
    for i, (x0, y0, _) in enumerate(holes, 1):
        spacer = cyl(6.5, z - top, x0, y0, top).cut(cyl(2.75, z - top + 2, x0, y0, top - 1))
        model.part(g, f'CradleSpacer{i}', 'Cradle lift-off standoff', spacer, 'Aluminium', 'steel')
    model.block(g, 'DroneReservation', 'MEASUREMENT_REQUIRED · FPV storage reservation',
                (x + (l - clearance[0]) / 2, -clearance[1] / 2, z + 4), tuple(clearance), 'Clearance volume', 'ghost',
                'A packaging allocation. Actual folded drone dimensions, fit, strap points and weight unknown.', role='reference')


def rover(pose, source, ap):
    name = f'MORX_{pose}'
    label = {'master': 'MOR-X V2.4 · Master / original arm pose', 'stow': 'MOR-X V2.4 · Arm stowed',
             'front': 'MOR-X V2.4 · Forward extension', 'lateral': 'MOR-X V2.4 · Lateral extension',
             'exploded': 'MOR-X V2.4 · Exploded assembly'}[pose]
    m = Model(name, label)
    top = frame(m)
    drive(m)
    electronics(m, top)
    arm(m, top, pose, source, ap)
    drone(m, top)
    if pose == 'exploded':
        explode(m)
    m.doc.recompute()
    return m


def explode(m):
    offsets = {'ElectronicsBay': (0, 0, 100), 'BatteryBay': (0, 0, -61), 'ArmSupport': (0, 0, 51),
               'XArm': (0, 0, 123), 'DroneCradle': (-28, 0, 57)}
    for name, offset in offsets.items():
        g = m.groups[name]
        p = g.Placement
        p.Base += V(*offset)
        g.Placement = p
    for front in ('Front', 'Rear'):
        for side, y in (('Left', 1), ('Right', -1)):
            g = m.groups[front + side]
            g.Placement = placement(20 if front == 'Front' else -20, y * 49, -12)
            m.groups['Wheel' + front + side].Placement = placement(y=y * 55)
            o = m.doc.getObject('Coupler' + front + side)
            p = o.Placement
            p.Base += V(0, y * 24, 0)
            o.Placement = p


def wearables(side):
    g = Model(f'Wearable_{side}', f'MOR-X · {side} hand controller concept')
    case = g.group('Case', f'{side} pod / removable strap')
    modules = g.group('Controls', 'Module fit envelopes')
    L, W = D['hand_pod_xy']
    H = D['hand_pod_lid_z']
    shell = box(0, 0, 0, L, W, H).cut(box(2.5, 2.5, 2.5, L - 5, W - 5, H))
    shell = shell.cut(box(L - 4 if side == 'Left' else -1, W / 2 - 5, 8, 5, 10, 6))
    holes = [(x, y, 3.2) for x in (5.5, L - 5.5) for y in (5.5, W - 5.5)]
    shell = fuse([shell, *[cyl(3.45, H - 2.5, x, y, 2.5) for x, y, _ in holes]])
    shell = shell.cut([cyl(1.25, 7, x, y, H - 6) for x, y, _ in holes])
    for yy in (-5, W):
        keeper = box(11, yy, 3, L - 22, 5, 6).cut(box(17, yy - 1, 4.5, L - 34, 7, 3))
        shell = shell.fuse(keeper)
    g.part(case, 'PodBase', 'Compartment shell with strap guides', shell.removeSplitter(), 'PETG', 'dark',
           'Pod footprint only. Determine strap length and hand/wrist fit on user.', custom='wearable_base',
           dims=f'{L} × {W} × {H}; strap guides extend 5 mm each side')
    jx = 21 if side == 'Left' else L - 21
    buttons_x = L - 21 if side == 'Left' else 21
    lid = drilled_plate(0, 0, H, L, W, 2.5, holes + [(jx, W / 2, 20), (buttons_x, 19, 6.5), (buttons_x, 34, 6.5)])
    g.part(case, 'PodLid', 'Control faceplate', lid, 'PETG', 'blue' if side == 'Left' else 'orange',
           'Generic sensor enclosure. Verify joystick board and travel.', custom='wearable_lid',
           dims=f'{L} × {W} × 2.5; Ø20 joystick; 2 × Ø6.5 buttons; 4 × Ø3.2')
    g.block(modules, 'JoystickPCB', 'PS2 analog thumbstick body envelope', (jx - 12, W / 2 - 12, 6), (24, 24, 10), 'PCB and plastic', 'pcb')
    g.part(modules, 'JoystickKnob', 'Joystick knob and travel reserve', cyl(8, 6, jx, W / 2, H - .25), 'Plastic', 'dark')
    for i, y in enumerate((19, 34), 1):
        g.part(modules, f'Button{i}', f'Panel button {i} envelope', cyl(3, 7, buttons_x, y, H - 3), 'Plastic', 'steel')
    other = 42 if side == 'Left' else 8
    g.block(modules, 'LiPo500', '3.7 V 500 mAh pack · measurement required', (other, 13, 2.5), (23, 27, 6), 'Purchased LiPo pack', 'blue')
    cpu_x = jx - 11
    imu_x = 22 if side == 'Left' else L - 40
    charge_x = L - 18 if side == 'Left' else 2.5
    for n, l, xyz, dims in [('ESP', 'ESP32-C3 Super Mini', (cpu_x, W / 2 - 9, 2.5), (22, 18, 3)),
                            ('IMU', 'MPU6050', (imu_x, 39, 2.5), (18, 10, 3)),
                            ('Charger', 'Charge/protect module', (charge_x, W / 2 - 4.5, 9), (15.5, 9, 4)),
                            ('Switch', 'Side power switch', (33, W - 6.5, 8), (12, 4, 4))]:
        g.block(modules, n, f'{l} provisional envelope', xyz, dims, 'PCB and plastic', 'pcb', 'MEASUREMENT_REQUIRED')
    g.doc.recompute()
    return g


def export_step(objects, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    Import.export(objects, str(path))


def save(model, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    model.doc.recompute()
    model.doc.saveAs(str(path))


def export_master(model):
    for group, path in [('Frame', 'chassis/Chassis'), ('Drivetrain', 'drivetrain/Drivetrain'), ('Electronics', 'electronics/Electronics'),
                        ('XArm', 'x-arm/X-ARM_Integrated'), ('ArmSupport', 'x-arm/Arm_Mount'), ('DroneCradle', 'drone_cradle/Storage_Cradle')]:
        sub = App.newDocument(group + '_Module')
        copy = sub.copyObject(model.groups[group], True)
        sub.Label = model.groups[group].Label
        sub.recompute()
        f = ROOT / 'freecad' / f'{path}.FCStd'
        f.parent.mkdir(parents=True, exist_ok=True)
        sub.saveAs(str(f))
        # Reservation and cable spaces remain in native files. STEP carries hardware geometry.
        for obj in list(sub.Objects):
            if getattr(obj, 'AnalysisRole', '') == 'reference':
                sub.removeObject(obj.Name)
        sub.recompute()
        export_step([copy], ROOT / 'exports/step' / f'{path.split("/")[-1]}.step')
        App.closeDocument(sub.Name)
    full = App.newDocument('MORX_StepExport')
    names = ('Frame', 'Drivetrain', 'Electronics', 'ArmSupport', 'XArm', 'DroneCradle')
    groups = [full.copyObject(model.groups[name], True) for name in names]
    for original, copy in zip(names, groups):
        copy.Placement = model.groups[original].Placement
    for obj in list(full.Objects):
        if getattr(obj, 'AnalysisRole', '') == 'reference':
            full.removeObject(obj.Name)
    full.recompute()
    export_step(groups, ROOT / 'exports/step/MOR-X_Assembly.step')
    App.closeDocument(full.Name)


def export_printables(model):
    directory = ROOT / 'exports/stl'
    directory.mkdir(parents=True, exist_ok=True)
    for obj, kind in model.custom:
        if obj.MaterialSpec != 'PETG':
            continue
        shape = obj.Shape.copy()
        b = shape.BoundBox
        shape.translate(V(-b.XMin, -b.YMin, -b.ZMin))
        prefix = model.doc.Name + '_' if model.doc.Name.startswith('Wearable_') else ''
        Mesh.Mesh(shape.tessellate(.12)).write(str(directory / f'{prefix}{kind}.stl'))


def original_arm_source(override=None):
    relative = Path(PROV['arm_original'])
    choices = (Path(override),) if override is not None else (
        ROOT.parent / relative, ROOT.parent / Path(*relative.parts[1:]))
    for choice in choices:
        if choice.is_file():
            path = choice.resolve()
            if hashlib.sha256(path.read_bytes()).hexdigest() != PROV['arm_original_sha256']:
                raise ValueError('Authentic Rev A FreeCAD input hash differs from the documented source.')
            return path
    raise FileNotFoundError('Expected the original L1ARM.V1.FCStd beside the staging folder or --arm-source.')


def main():
    App.ParamGet('User parameter:BaseApp/Preferences/Document').SetInt('CountBackupFiles', 0)
    parser = argparse.ArgumentParser()
    parser.add_argument('--master-only', action='store_true')
    parser.add_argument('--arm-source', type=Path)
    opts = parser.parse_args()
    original = original_arm_source(opts.arm_source)
    ap = original.parent.parent / 'mechanical/parameters.json'
    for pose, file in [('master', 'MOR-X_MASTER.FCStd'), ('stow', 'x-arm/MOR-X_ARM_STOW.FCStd'),
                       ('front', 'x-arm/MOR-X_ARM_FORWARD.FCStd'), ('lateral', 'x-arm/MOR-X_ARM_LATERAL.FCStd'),
                       ('exploded', '../exploded/MOR-X_EXPLODED.FCStd')]:
        print(f'Building {pose}', flush=True)
        model = rover(pose, original, ap)
        save(model, ROOT / 'freecad' / file)
        if pose == 'master' and not opts.master_only:
            export_master(model)
            export_printables(model)
        App.closeDocument(model.doc.Name)
        if opts.master_only:
            return
    for side in ('Left', 'Right'):
        model = wearables(side)
        save(model, ROOT / 'freecad/wearable_controllers' / f'{side}_Controller.FCStd')
        export_printables(model)
        export_step([model.groups['Case'], model.groups['Controls']], ROOT / 'exports/step' / f'{side}_Controller.step')
        App.closeDocument(model.doc.Name)


if __name__ == '__main__':
    main()
