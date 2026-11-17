"""Export CAD tessellations and local part edges for auditable drawings/rendering."""
import FreeCAD as A,Part,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
data={'assemblies':{},'parts':[]}
for label,file in [('home','MOR_ARM_RevA.FCStd'),('stow','MOR_ARM_Stow.FCStd'),('exploded','MOR_ARM_Exploded.FCStd')]:
    d=A.openDocument(str(ROOT/'cad'/file));out=[]
    for obj in d.Objects:
        if not hasattr(obj,'Shape') or obj.Shape.isNull():continue
        verts,faces=obj.Shape.tessellate(.3)
        out.append({'name':obj.Name,'vertices':[list(v) for v in verts],'faces':faces})
    data['assemblies'][label]=out
manifest=json.loads((ROOT/'test_results/cad_validation.json').read_text())
for row in manifest['parts']:
    if row['kind']!='printed':continue
    shape=Part.Shape();shape.read(str(ROOT/'cad'/(row['name']+'.brep')))
    edges=[]
    for edge in shape.Edges:
        try:edges.append([list(v) for v in edge.discretize(Deflection=.2)])
        except Exception:edges.append([list(v.Point) for v in edge.Vertexes])
    data['parts'].append({'name':row['name'],'edges':edges,'note':row['note'],'mass_g':row['mass_g_PETG_if_printed']})
(ROOT/'drawings/cad_geometry.json').write_text(json.dumps(data))
print('CAD meshes and local BRep edges exported')
