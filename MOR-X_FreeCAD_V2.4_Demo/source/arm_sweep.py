"""Sample the authenticated Rev A frames in FreeCAD. Discrete CAD-only sweep."""
import argparse
from math import ceil
import json
from pathlib import Path

import FreeCAD as App

from build_morx import PROV, ROOT, arm_frames, original_arm_source
from validation import ANALYSIS, clash, physical, shapes


def sweep(doc, source_parameters, path):
    points = [PROV[name] for name in path]
    findings = []
    total = 0
    for start, end in zip(points, points[1:]):
        steps = ceil(max(abs(a - b) for a, b in zip(start, end)) / 5)
        for index in range(steps + 1):
            q = [a + (b - a) * index / steps for a, b in zip(start, end)]
            frames = arm_frames(q, source_parameters)
            for name, transform in frames.items():
                doc.getObject('Arm_' + name).Placement = transform
            doc.recompute()
            data = shapes(doc)
            external, external_errors = clash(data, lambda a, b: physical(a) and physical(b) and
                                              ((a.AnalysisRole == 'arm') != (b.AnalysisRole == 'arm')))
            internal, internal_errors = clash({k: v for k, v in data.items() if v[0].AnalysisRole == 'arm'},
                                              lambda a, b: a.MaterialSpec != 'Cable reference' and b.MaterialSpec != 'Cable reference')
            if external or internal or external_errors or internal_errors:
                findings.append({'pose_deg': [round(v, 3) for v in q], 'external_mm3': external,
                                 'internal_mm3': internal, 'errors': external_errors + internal_errors})
            total += 1
    return {'samples': total, 'events': findings, 'path': path, 'max_joint_increment_deg': 5}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--arm-source', type=Path)
    original = original_arm_source(parser.parse_args().arm_source)
    source_parameters = json.loads((original.parent.parent / 'mechanical/parameters.json').read_text())
    doc = App.openDocument(str(ROOT / 'freecad/MOR-X_MASTER.FCStd'))
    results = sweep(doc, source_parameters, ['arm_stow', 'arm_original_pose', 'arm_front_extension', 'arm_lateral_extension'])
    (ANALYSIS / 'arm_sweep.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    App.closeDocument(doc.Name)
    print(f'{results["samples"]} samples, {len(results["events"])} with reported overlaps or Boolean failures.')


if __name__ == '__main__':
    main()
