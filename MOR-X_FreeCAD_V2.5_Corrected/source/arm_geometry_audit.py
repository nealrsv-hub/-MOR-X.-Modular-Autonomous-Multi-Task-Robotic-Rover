"""Reproduce Rev A geometry failures and compare Rev B against actual FreeCAD solids."""
import json

import FreeCAD as App
import Part
from FreeCAD import Vector as V

from base_geometry import ROOT, original_arm_source, box
from revision_geometry import R, replacements


def bounds(s):
    b = s.optimalBoundingBox(False, False)
    return [round(v, 5) for v in (b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax)]


def overlap(a, b):
    return a.common(b).Volume


def rotate(s, angle):
    shape = s.copy()
    shape.rotate(V(), V(0, 0, 1), angle)
    return shape


def main():
    doc = App.openDocument(str(original_arm_source()))
    keys = ('ShoulderCheekL', 'ShoulderCheekR', 'BasePlate', 'YawStop1', 'YawStopM1', 'YawTurntable')
    old = {'XA_' + k: doc.getObject(k).Shape.copy() for k in keys}
    new = replacements(old)
    previous = old['XA_ShoulderCheekL']
    candidate = new['XA_ShoulderCheekL']
    replay = []
    for angle in (50, 55, 60):
        intersection = rotate(previous, angle).common(old['XA_YawStopM1'])
        replay.append({'yaw_deg': angle, 'mm3': intersection.Volume, 'local_bounds': bounds(intersection)})

    trim_tool = box(-60, -60, R['stop_face_top_z'], 120, 120, 20)
    trim = {k: old[k].cut(trim_tool) for k in ('XA_YawStop1', 'XA_YawStopM1')}
    scans = {}
    for name, stops in [('height_trim_only', trim), ('anchored_low_head', new)]:
        records = []
        for k in ('XA_YawStop1', 'XA_YawStopM1'):
            for moving in ('XA_ShoulderCheekL', 'XA_YawTurntable'):
                s = candidate if moving in new else old[moving]
                distances = [(rotate(s, n).distToShape(stops[k])[0], n) for n in range(-80, 81)]
                distance, angle = min(distances)
                records.append({'pair': [k, moving], 'minimum_mm': distance, 'at_deg': angle})
        scans[name] = records
    contacts = {}
    for side, k in [(1, 'XA_YawStop1'), (-1, 'XA_YawStopM1')]:
        steps = range(800, 901, round(R['yaw_contact_sample_deg'] * 10))
        contacts[k] = next((side * i / 10 for i in steps
                            if overlap(rotate(old['XA_YawTurntable'], side * i / 10), new[k]) > .05), None)

    eye = [(x, Part.makeCylinder(1.5, 6, V(x, -26, 85), V(0, 1, 0))) for x in (-38, -35, -32, 11, 14, 17)]
    holes = [(x, y, Part.makeCylinder(1.5, 13, V(x,y,-1))) for x in (-8,8) for y in (-41,41)]
    data = {'rev_a_replay': replay, 'rev_a_cheek_solids': [{'bounds':bounds(s), 'mm3':s.Volume} for s in previous.Solids],
            'cheek_separation_rev_a_mm': previous.Solids[0].distToShape(previous.Solids[1])[0],
            'rev_b_parts': {k:{'bounds':bounds(v), 'solids':len(v.Solids), 'valid':v.isValid(), 'mm3':v.Volume} for k,v in new.items()},
            'original_cheek_material_lost_mm3': previous.cut(candidate).Volume,
            'ear_slot_pin_gauge_intersection_mm3': {x:overlap(candidate, shape) for x,shape in eye},
            'base_stop_bolt_gauge_intersection_mm3': {f'{x},{y}':overlap(new['XA_BasePlate'], shape) for x,y,shape in holes},
            'stop_comparison':scans, 'intentional_yaw_stop_0_05mm3_contact_deg':contacts}
    App.closeDocument(doc.Name)
    (ROOT / 'analysis/arm_geometry_audit.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
    print(json.dumps(data, indent=2))


if __name__ == '__main__':
    main()
