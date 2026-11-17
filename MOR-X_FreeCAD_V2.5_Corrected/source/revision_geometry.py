"""Local Rev A coordinate geometry for the four targeted X-ARM Rev B parts."""
import Part
from FreeCAD import Vector as V
from base_geometry import P, box, cyl, fuse

R = P['revision_25']
CORRECTED = ('XA_ShoulderCheekL', 'XA_BasePlate', 'XA_YawStop1', 'XA_YawStopM1')


def signed_box(x, low_y, high_y, z, width, height, side):
    return box(x, low_y if side > 0 else -high_y, z, width, high_y - low_y, height)


def cheek(original):
    x = R['cheek_front_x']
    lo, hi = R['cheek_front_ligament_z']
    y, thickness = -25, 4
    front_web = box(17, y, lo, x - 17, thickness, hi - lo)
    cap_lap = box(9, y, 95.5, x - 9, thickness, hi - 95.5)
    foot_lap = box(13, y, 67, x - 13, thickness, 8)
    rear_ear = box(R['cheek_rear_x'], y, 77, -31.95 - R['cheek_rear_x'], thickness, 15)
    result = fuse([original, front_web, cap_lap, foot_lap, rear_ear])
    # Preserve the original servo opening and both original capsule slot centers.
    cutters = [box(-32, -26, 74.5, 43, 6, 21)]
    radius = R['cheek_ear_slot_radius']
    half = R['cheek_slot_center_travel_mm'] / 2
    for x in R['cheek_original_slot_centres_x']:
        cutters += [cyl(radius, 6, x - half, -26, 85, (0, 1, 0)),
                    cyl(radius, 6, x + half, -26, 85, (0, 1, 0)),
                    box(x - half, -26, 85 - radius, 2 * half, 6, 2 * radius)]
    return result.cut(cutters).removeSplitter()


def base_plate(original):
    cuts = []
    radius = R['stop_base_hole_d'] / 2
    entry = R['stop_base_countersink_d'] / 2
    for x in (-R['stop_fastener_x'], R['stop_fastener_x']):
        for y in (-R['stop_fastener_abs_y'], R['stop_fastener_abs_y']):
            cuts.append(cyl(radius, 7, x, y, -1))
            cuts.append(Part.makeCone(entry, radius, entry - radius, V(x, y, 0)))
    return original.cut(cuts).removeSplitter()


def yaw_stop(side):
    half = R['stop_plate_half_width_x']
    y0, y1 = R['stop_plate_inner_y'], R['stop_plate_outer_y']
    foot_top = R['stop_plate_top_z']
    post_half = R['stop_post_half_width_x']
    tip_half = R['stop_tip_half_width_x']
    pieces = [signed_box(-half, y0, y1, 5, 2 * half, foot_top - 5, side),
              signed_box(-post_half, R['stop_post_inner_y'], R['stop_post_outer_y'], foot_top,
                         2 * post_half, R['stop_post_top_z'] - foot_top, side),
              signed_box(-tip_half, R['stop_tip_inner_y'], R['stop_tip_outer_y'], R['stop_tip_bottom_z'],
                         2 * tip_half, R['stop_face_top_z'] - R['stop_tip_bottom_z'], side)]
    # CAD bores are tap drills. Use M3×0.5, 5 mm effective engagement after assembly.
    holes = [cyl(1.25, 6.5, x, side * R['stop_fastener_abs_y'], 4.7)
             for x in (-R['stop_fastener_x'], R['stop_fastener_x'])]
    return fuse(pieces).cut(holes).removeSplitter()


def replacements(shapes):
    return {'XA_ShoulderCheekL': cheek(shapes['XA_ShoulderCheekL']),
            'XA_BasePlate': base_plate(shapes['XA_BasePlate']),
            'XA_YawStop1': yaw_stop(1), 'XA_YawStopM1': yaw_stop(-1)}
