"""BRep collision sampling on a proposed home/stow motion; not continuous proof."""
import FreeCAD as A,Part,json,math,itertools
from FreeCAD import Vector as V
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=json.loads((ROOT/'mechanical/parameters.json').read_text())
d=A.openDocument(str(ROOT/'cad/MOR_ARM_RevA.FCStd'))
objects=[o for o in d.Objects if hasattr(o,'Shape') and not o.Shape.isNull()]
def frames(q):
    s=q[1];e=s+q[2];w=e+q[3];L=P['upper_mm'];l=P['forearm_mm'];h=P['shoulder_height_mm']
    def loc(x=0,z=0,p=0):return A.Placement(V(x,0,z),A.Rotation(V(0,1,0),-p))
    ex=L*math.cos(math.radians(s));ez=h+L*math.sin(math.radians(s));wx=ex+l*math.cos(math.radians(e));wz=ez+l*math.sin(math.radians(e))
    return dict(U=loc(z=h,p=s),E=loc(ex,ez,s),F=loc(ex,ez,e),W=loc(wx,wz,e),T=loc(wx,wz,w))
def group(name):
    if name.startswith(('Upper','ShoulderHorn','ShoulderIdler','CounterbalanceMoving','CableClip0')):return 'U'
    if name.startswith(('ElbowServo','ElbowMount','ElbowBearing')):return 'E'
    if name.startswith(('Fore','ElbowHorn','ElbowIdler','CableClip1')):return 'F'
    if name.startswith(('WristServo','WristMount')):return 'W'
    if name.startswith(('WristHorn','WristOutput','WristIdler','QuickChange','Gripper','Tendon','Jaw','Finger','Compliant')):return 'T'
    return None
old=frames(P['home_deg']);local={}
for o in objects:
    sh=o.Shape.copy();g=group(o.Name)
    if g:sh.Placement=old[g].inverse().multiply(sh.Placement)
    local[o.Name]=sh
rows=[];all_hits=[]
for n in range(21):
    q=[a+(b-a)*n/20 for a,b in zip(P['home_deg'],P['stow_deg'])];f=frames(q);shapes=[]
    for o in objects:
        sh=local[o.Name].copy();g=group(o.Name)
        if g:sh.Placement=f[g].multiply(sh.Placement)
        shapes.append((o.Name,sh,g))
    hits=[]
    for (na,a,ga),(nb,b,gb) in itertools.combinations(shapes,2):
        if ga==gb:continue
        if not a.BoundBox.intersect(b.BoundBox):continue
        volume=a.common(b).Volume
        if volume>.05:hits.append([na,nb,round(volume,3)])
    rows.append({'fraction':n/20,'q_deg':q,'intersections':hits})
    if hits:all_hits.extend(hits)
    if n==20:
        for o,(_,sh,_) in zip(objects,shapes):o.Shape=sh
        d.recompute();d.saveAs(str(ROOT/'cad/MOR_ARM_Stow.FCStd'))
        Part.export(objects,str(ROOT/'step/MOR_ARM_stow.step'))
result={'status':'FAIL' if all_hits else 'PASS','method':'21 BRep snapshots, linear joint-space HOME to STOW; same-group static checked separately',
 'samples':rows,'limitations':'Not continuous collision detection; no cable deformation, hardware screw heads or measured servo ears; only this path.'}
(ROOT/'test_results/cad_motion.json').write_text(json.dumps(result,indent=2));print(json.dumps({'status':result['status'],'colliding_samples':sum(bool(r['intersections']) for r in rows),'unique_pairs':list(set((a,b) for a,b,_ in all_hits))},indent=2))
