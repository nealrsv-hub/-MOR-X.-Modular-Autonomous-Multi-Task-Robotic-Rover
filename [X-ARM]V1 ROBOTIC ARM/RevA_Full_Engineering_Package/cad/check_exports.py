"""Reopen the delivery formats with the installed FreeCAD kernel."""
from pathlib import Path
import json,hashlib
import FreeCAD as A,Part,Mesh
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'test_results/cad_validation.json').read_text())
rows=[]
for r in manifest['parts']:
    if r['kind']!='printed':continue
    path=ROOT/'stl'/(r['name']+'.stl');mesh=Mesh.Mesh(str(path))
    rows.append({'name':r['name'],'facets':mesh.CountFacets,'closed_solid_mesh':mesh.isSolid(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
assembly=Part.read(str(ROOT/'step/MOR_ARM_complete.step'))
native=A.openDocument(str(ROOT/'cad/MOR_ARM_RevA.FCStd'))
objects=[o for o in native.Objects if hasattr(o,'Shape') and not o.Shape.isNull()]
ok=all(r['closed_solid_mesh'] and r['facets']>0 for r in rows) and assembly.isValid() and len(objects)==len(manifest['parts'])
out={'status':'PASS' if ok else 'FAIL','STL_meshes':rows,'STEP_valid':assembly.isValid(),'STEP_solids':len(assembly.Solids),'native_shape_objects':len(objects),'limitations':'Closed solid tessellations only; not a slicer/support, minimum-wall, tolerance or printer qualification.'}
(ROOT/'test_results/export_validation.json').write_text(json.dumps(out,indent=2))
print(json.dumps({k:v for k,v in out.items() if k!='STL_meshes'},indent=2))
if not ok:raise RuntimeError('Export validation failed')
