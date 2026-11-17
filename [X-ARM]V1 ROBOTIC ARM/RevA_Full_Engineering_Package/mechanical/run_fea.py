"""STEP-derived upper-rail FEA, C3D10 isotropic PETG, two mesh sizes.
Clamped proximal end-zone idealization; NOT a bolted joint contact analysis.
"""
from pathlib import Path
import gmsh,meshio,numpy as np,json,subprocess,re,argparse
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'test_results/fea';OUT.mkdir(exist_ok=True)
results=[]
parser=argparse.ArgumentParser();parser.add_argument('--component',choices=('upper','forearm'),default='upper')
component=parser.parse_args().component
params=json.loads((ROOT/'mechanical/parameters.json').read_text())
length=params['upper_mm'] if component=='upper' else params['forearm_mm']
part='UpperRailR' if component=='upper' else 'ForearmRailR'
angle=params['home_deg'][1] if component=='upper' else sum(params['home_deg'][1:3])
origin=np.array([0.,0.,params['shoulder_height_mm']])
if component=='forearm':
    s=np.radians(params['home_deg'][1]);origin+=np.array([params['upper_mm']*np.cos(s),0,params['upper_mm']*np.sin(s)])
for size in (3.,2.):
    label=component+'_rail_'+str(size).replace('.','p');job=OUT/label
    gmsh.initialize()
    try:
        gmsh.option.setNumber('General.Terminal',0);gmsh.model.add(label)
        gmsh.model.occ.importShapes(str(ROOT/'step'/(part+'.step')));gmsh.model.occ.synchronize()
        gmsh.option.setNumber('Mesh.MeshSizeMin',size*.6);gmsh.option.setNumber('Mesh.MeshSizeMax',size)
        # Slotted forearm edges produced inverted curved quadratic elements.
        # Straight midside geometry preserves positive linear-tetra Jacobians;
        # displacement interpolation remains quadratic. Refine for boundary accuracy.
        if component=='forearm':gmsh.option.setNumber('Mesh.SecondOrderLinear',1)
        gmsh.model.mesh.generate(3);gmsh.model.mesh.setOrder(2);gmsh.write(str(job)+'.msh')
    finally:gmsh.finalize()
    mesh=meshio.read(str(job)+'.msh');points=np.array(mesh.points)
    cells=np.vstack([c.data for c in mesh.cells if c.type=='tetra10'])
    # STEP is assembly-positioned. Transform back to local upper-link coordinates.
    theta=np.radians(angle);R=np.array([[np.cos(theta),0,np.sin(theta)],[0,1,0],[-np.sin(theta),0,np.cos(theta)]])
    local=(points-origin)@R.T
    fixed=np.where(local[:,0]<8)[0]+1;tip=np.where(local[:,0]>length-8)[0]+1
    assert len(fixed)>10 and len(tip)>10
    # Each rail gets half of the current horizontal dynamic shoulder moment.
    engineering=json.loads((ROOT/'test_results/engineering.json').read_text())
    force=-engineering['screen_dynamic_Nm'][0 if component=='upper' else 1]*1000/length/2
    with open(str(job)+'.inp','w') as f:
        f.write('*HEADING\nMOR ARM upper rail, mm N MPa; isotropic screening\n*NODE\n')
        for i,p in enumerate(local,1):f.write(f'{i}, {p[0]:.9g}, {p[1]:.9g}, {p[2]:.9g}\n')
        f.write('*ELEMENT,TYPE=C3D10,ELSET=EALL\n')
        # meshio already maps Gmsh tetra10 to its standard ordering, matching C3D10.
        for i,c in enumerate(cells,1):f.write(str(i)+', '+', '.join(str(j+1) for j in c)+'\n')
        for name,ids in [('FIX',fixed),('TIP',tip)]:
            f.write('*NSET,NSET='+name+'\n')
            for i in range(0,len(ids),12):f.write(', '.join(map(str,ids[i:i+12]))+'\n')
        f.write('*MATERIAL,NAME=PETG\n*ELASTIC\n1400, .38\n*SOLID SECTION,ELSET=EALL,MATERIAL=PETG\n*STEP\n*STATIC\n*BOUNDARY\nFIX,1,3,0\n*CLOAD\n')
        for n in tip:f.write(f'{n},3,{force/len(tip):.9g}\n')
        f.write('*NODE PRINT,NSET=TIP\nU\n*EL PRINT,ELSET=EALL\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n')
    proc=subprocess.run(['ccx',label],cwd=OUT,capture_output=True,text=True,timeout=120)
    (OUT/(label+'.log')).write_text(proc.stdout+proc.stderr)
    if proc.returncode:raise RuntimeError(proc.stdout[-2500:]+proc.stderr)
    text=Path(str(job)+'.dat').read_text();disps=[];vm=[];mode=''
    for line in text.splitlines():
        if 'displacements (' in line:mode='u';continue
        if 'stresses (' in line:mode='s';continue
        vals=line.split()
        if mode=='u' and len(vals)==4 and vals[0].isdigit():disps.append(float(vals[3]))
        if mode=='s' and len(vals)==8 and vals[0].isdigit():
            sx,sy,sz,txy,txz,tyz=map(float,vals[2:]);vm.append(np.sqrt(((sx-sy)**2+(sy-sz)**2+(sz-sx)**2)/2+3*(txy*txy+txz*txz+tyz*tyz)))
    assert disps and vm and all(np.isfinite(disps))
    results.append({'mesh_max_mm':size,'nodes':len(points),'elements_C3D10':len(cells),'force_N_per_rail':force,
        'mean_tip_z_mm':float(np.mean(disps)),'peak_von_mises_MPa':float(max(vm)),
        'allowable_MPa':8.,'stress_screen':'PASS' if max(vm)<8 else 'FAIL','solver_returncode':proc.returncode})
change=abs(results[1]['mean_tip_z_mm']/results[0]['mean_tip_z_mm']-1)
out={'tool':'Gmsh/meshio/CalculiX 2.21','component':component,'results':results,'displacement_mesh_change_fraction':change,
    'convergence_status':'PASS' if change<.10 else 'FAIL','criterion':'<10% average tip displacement change; peak stress not proven converged',
    'limitations':'One actual '+component+' rail only. Isotropic E=1400MPa nu=.38 uncalibrated; fixed end-zone suppresses joint compliance. Concentrated distributed-node tip equivalent moment; no orthotropy, fatigue, creep, servo horn, bolt or assembly contacts.'}
(ROOT/'test_results'/('fea_results.json' if component=='upper' else 'fea_forearm_results.json')).write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
