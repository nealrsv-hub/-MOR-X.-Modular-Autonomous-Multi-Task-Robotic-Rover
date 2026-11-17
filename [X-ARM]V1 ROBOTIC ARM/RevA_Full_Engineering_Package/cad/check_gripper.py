"""Actual BRep jaw closure snapshots. Tendons are routing references, excluded."""
import FreeCAD as A, Part, json, itertools
from FreeCAD import Vector as V
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
d=A.openDocument(str(ROOT/'cad/MOR_ARM_RevA.FCStd'))
parts=[o for o in d.Objects if hasattr(o,'Shape') and not o.Shape.isNull() and not o.Name.startswith('TendonL') and not o.Name.startswith('TendonR')]
rows=[]
for stroke in (0,2.5,5,7.5,10,12.5):
    shapes=[]
    for o in parts:
        sh=o.Shape.copy()
        if o.Name.startswith(('JawCarriage','JawRetainer','CompliantPad')):
            sh.translate(V(0,stroke if o.Name.endswith('L') else -stroke,0))
        shapes.append((o.Name,sh))
    hits=[]
    for (na,a),(nb,b) in itertools.combinations(shapes,2):
        if not any(n.startswith(('JawCarriage','JawRetainer','CompliantPad')) for n in (na,nb)):continue
        if a.BoundBox.intersect(b.BoundBox):
            vol=a.common(b).Volume
            if vol>.05:hits.append([na,nb,round(vol,3)])
    rows.append({'stroke_each_mm':stroke,'pad_gap_mm':25-2*stroke,'intersections':hits})
result={'status':'FAIL' if any(r['intersections'] for r in rows) else 'PASS','method':'6 BRep closure samples HOME; 0.05mm3 overlap threshold','samples':rows,'limitations':'Ideal straight jaw translation only; no spring, tendon deformation, screws, object contact or asymmetric motion.'}
(ROOT/'test_results/gripper_clearance.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
