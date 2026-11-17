"""Discrete FreeCAD BRep verification of the V2.5 arm; run without physical motion."""
import argparse
import json
from math import ceil
from pathlib import Path

import FreeCAD as App

from base_geometry import PROV, ROOT, arm_frames, original_arm_source
from build_morx import MASTER
from revision_geometry import R
from validation import VOLUME_TOL, bboverlap, physical, shapes


def records(geometry):
    return [(name, shape, shape.BoundBox) for name, shape in geometry]


def pair_check(name, first, a, other, second, b, events):
    if bboverlap(a, b):
        try:
            volume = first.common(second).Volume
        except Exception as exc:
            events.append([name, other, str(exc)])
        else:
            if volume > VOLUME_TOL:
                events.append([name, other, round(volume, 5)])


def solve(doc, ap):
    movers = [(o.Name, o.getParentGeoFeatureGroup().Name.removeprefix('Arm_'), o.Shape.copy()) for o in doc.Objects
              if getattr(o, 'AnalysisRole', '') == 'arm' and o.MaterialSpec != 'Cable reference']
    fixed = records([(name, shape) for name, (o, shape) in shapes(doc).items() if o.AnalysisRole != 'arm' and physical(o)])
    base = doc.XArm.Placement
    test_rows = []

    def audit(caption, waypoints):
        event = []
        for q in waypoints:
            frame = {key: base.multiply(p) for key, p in arm_frames(q, ap).items()}
            pieces = []
            for name, group, shape in movers:
                s = shape.copy()
                s.Placement = frame[group].multiply(s.Placement)
                pieces.append((name, s))
            moving = records(pieces)
            internal, external = [], []
            for i, (name, first, b1) in enumerate(moving):
                for other, second, b2 in moving[i+1:]:
                    pair_check(name, first, b1, other, second, b2, internal)
                for other, second, b2 in fixed:
                    pair_check(name, first, b1, other, second, b2, external)
            if internal or external:
                event.append({'pose_deg': [round(v, 4) for v in q], 'internal': internal, 'external': external})
        test_rows.append({'test': caption, 'samples': len(waypoints), 'events': event})
        print(caption.encode('ascii', 'replace').decode('ascii'), len(waypoints), len(event), flush=True)

    q0, q1, q2 = (PROV[key] for key in ('arm_stow', 'arm_original_pose', 'arm_front_extension'))
    stop = R['yaw_limit_deg']
    for name, joint in [('stow', q0), ('home', q1), ('forward', q2)]:
        audit(f'Yaw −{stop}° to +{stop}°, {name} pitch', [[yaw]+joint[1:] for yaw in range(-stop, stop+1, R['yaw_sample_deg'])])
    for yaw in (-stop, 0, stop):
        sequence = []
        for qa, qb in ((q0, q1), (q1, q2)):
            n = ceil(max(abs(a-b) for a,b in zip(qa[1:],qb[1:])) / 5)
            sequence.extend([[yaw]+[a+(b-a)*i/n for a,b in zip(qa[1:],qb[1:])] for i in range(n+1)])
        audit(f'Stow → home → forward at fixed {yaw}° yaw', sequence)
    return {'tolerance_mm3': VOLUME_TOL, 'yaw_step_deg': R['yaw_sample_deg'], 'pitch_transition_step_max_deg':5,
            'excluded': ['symbolic tendons', 'non-solid packaging envelopes', 'unmodeled fasteners and flexible cables'],
            'tests': test_rows, 'samples':sum(row['samples'] for row in test_rows),
            'events':sum(len(row['events']) for row in test_rows)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--arm-source', type=Path)
    args = parser.parse_args()
    arm_source = original_arm_source(args.arm_source)
    ap = json.loads((arm_source.parent.parent / 'mechanical/parameters.json').read_text(encoding='utf-8'))
    doc = App.openDocument(str(ROOT / 'freecad' / MASTER))
    output = solve(doc, ap)
    App.closeDocument(doc.Name)
    (ROOT / 'analysis/arm_sweep.json').write_text(json.dumps(output, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
