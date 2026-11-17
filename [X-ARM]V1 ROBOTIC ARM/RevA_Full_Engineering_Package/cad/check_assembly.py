import FreeCAD as A,Part,json,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
d=A.openDocument(str(ROOT/'cad/MOR_ARM_RevA.FCStd'))
objects=[o for o in d.Objects if hasattr(o,'Shape') and not o.Shape.isNull()]
collisions=[]
for a,b in itertools.combinations(objects,2):
    if not a.Shape.BoundBox.intersect(b.Shape.BoundBox):continue
    vol=a.Shape.common(b.Shape).Volume
    if vol>.05:collisions.append({'a':a.Name,'b':b.Name,'intersection_mm3':vol})
printed=json.loads((ROOT/'test_results/cad_validation.json').read_text())
out={'tool':'FreeCAD BRep Boolean common, HOME pose','raw_intersections':collisions,
 'status':'FAIL' if collisions else 'PASS','criterion':'No unexplained positive solid overlap >0.05 mm3',
 'limitations':'Includes purchased envelope simplifications and tendon reference overlap; all contacts listed for manual disposition, none silently ignored. Not a swept collision certification.'}
(ROOT/'test_results/cad_interference.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
print('PRINTED MASSES')
for row in printed['parts']:
    if row['kind']=='printed':print(row['name'],round(row['mass_g_PETG_if_printed'],2))
