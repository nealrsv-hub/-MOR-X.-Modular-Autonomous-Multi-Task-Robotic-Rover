"""Run with FreeCAD's bundled python. All outputs stay under MOR-ARM.
Parametric SOURCE is authoritative; edit parameters.json then regenerate.
Purchased envelopes are clearance references, NOT production servo drawings.
"""
import FreeCAD as A
import Part,Mesh
from FreeCAD import Vector as V
import json,math,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P=json.loads((ROOT/'mechanical/parameters.json').read_text())
doc=A.newDocument('MOR_ARM_RevA')
records=[];components=[]
params=doc.addObject('App::FeaturePython','DesignParameters')
for key in ('upper_mm','forearm_mm','tool_mm','shoulder_height_mm','rail_thickness_mm','rail_height_mm','rail_web_mm'):
    params.addProperty('App::PropertyLength',key,'Geometry');setattr(params,key,P[key])
params.addProperty('App::PropertyString','Regenerate','Instructions')
params.Regenerate='Edit mechanical/parameters.json and rerun cad/build_freecad.py; shapes in this document are generated BReps.'

def box(x,y,z,dx,dy,dz):return Part.makeBox(dx,dy,dz,V(x,y,z))
def cyl(r,h,x=0,y=0,z=0,axis=(0,0,1)):return Part.makeCylinder(r,h,V(x,y,z),V(*axis))
def hole_y(s,x,z,r=1.7):return s.cut(cyl(r,160,x,-80,z,(0,1,0)))
def slot_y(s,x,z,length=6,r=1.7):
    cut=cyl(r,160,x-length/2,-80,z,(0,1,0)).fuse(cyl(r,160,x+length/2,-80,z,(0,1,0))).fuse(box(x-length/2,-80,z-r,length,160,2*r))
    return s.cut(cut)
def loc(x=0,y=0,z=0,pitch=0,yaw=0):return A.Placement(V(x,y,z),A.Rotation(V(0,0,1),yaw).multiply(A.Rotation(V(0,1,0),-pitch)))
def add(name,shape,frame=None,kind='printed',color=(.1,.65,.7),note=''):
    obj=doc.addObject('PartDesign::Feature',name)
    obj.Shape=shape.removeSplitter()
    if frame:obj.Placement=frame
    obj.addProperty('App::PropertyString','Manufacturing','MOR_ARM');obj.Manufacturing=note or kind
    if hasattr(obj,'ViewObject') and obj.ViewObject:obj.ViewObject.ShapeColor=color
    sh=obj.Shape
    records.append({'name':name,'kind':kind,'valid':sh.isValid(),'solids':len(sh.Solids),'volume_mm3':sh.Volume,
       'mass_g_PETG_if_printed':sh.Volume*.00127 if kind=='printed' else None,
       'bbox_mm':[sh.BoundBox.XLength,sh.BoundBox.YLength,sh.BoundBox.ZLength],
       'local_COM_mm':list(sum((s.CenterOfMass*s.Volume for s in shape.Solids),V())/shape.Volume),'note':note})
    components.append((name,obj,kind))
    if kind=='printed':
        # Local export, translate minimum Z to bed; choose orientation in manufacturing guide.
        local=shape.copy();bb=local.BoundBox;local.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
        Part.export([obj],str(ROOT/'step'/f'{name}.step'))
        mesh=Mesh.Mesh(local.tessellate(.15));mesh.write(str(ROOT/'stl'/f'{name}.stl'))
        shape.exportBrep(str(ROOT/'cad'/f'{name}.brep'))
    return obj

def rail(length,y,t,height=20,web=4):
    r=height/2
    s=box(0,y,-r,length,t,height).fuse(cyl(r,t,0,y,0,(0,1,0))).fuse(cyl(r,t,length,y,0,(0,1,0)))
    # Window keeps solid 20mm end zones; interior radii avoid sharp corners.
    if length>45 and height>2*web:
        win=box(22,y-1,-r+web,length-44,t+2,height-2*web)
        try:win=win.makeFillet(2,[e for e in win.Edges if abs(e.Length-(t+2))<1e-5])
        except Exception:pass
        s=s.cut(win)
    for x in (0,length):s=hole_y(s,x,0,2.65)
    for x in (9,length-9):
        for z in (-5,5):s=hole_y(s,x,z)
    # End reinforcement and mounting-hole pads tie the servo brackets into each link.
    capheight=32 if length==P['upper_mm'] else 24
    capleft=37 if length==P['upper_mm'] else 23
    s=s.fuse(box(length-capleft,y,-capheight/2,capleft+12,t,capheight))
    s=hole_y(s,length,0,2.65)
    if length==P['upper_mm']:
        for x in (length-20,length-10):s=hole_y(s,x,12)
    else:
        for x in (length-20,length+9):s=slot_y(s,x,9,3)
    # Repeat spacer holes after cap fusion, including revised distal spacer station.
    for x in (9,length-26):
        for z in (-5,5):s=hole_y(s,x,z)
    return s

def servo_standard(name,frame,y=-67):
    # Shaft projected x=0. Offset 10mm is UNVERIFIED and deliberately documented.
    body=box(-30.7,y,-9.85,40.7,42.9,19.7)
    return add(name,body,frame,'purchased_envelope',(.25,.25,.28),'MG996R body 40.7x19.7x42.9 manufacturer; shaft offset/ears MEASURE before printing')
def servo_micro(name,frame,y=-42):
    return add(name,box(-15,y,-6.1,22.8,28.5,12.2),frame,'purchased_envelope',(.25,.25,.28),'MG90S envelope: verify actual purchased batch and shaft offset')
def horn(name,frame,y):
    s=cyl(8,2,0,y,0,(0,1,0)).fuse(box(0,y,-4,16,2,8))
    s=hole_y(s,0,0,2.65);s=hole_y(s,9,0,1.7)
    return add(name,s,frame,'purchased_envelope',(.7,.7,.72),'Use supplied servo horn; hole geometry MEASURE; do not print splines')
def bearing(name,frame,y,r=8):return add(name,cyl(r,5,0,y,0,(0,1,0)).cut(cyl(2.5,5,0,y,0,(0,1,0))),frame,'purchased_envelope',(.65,.65,.68),'625 bearing 5x16x5 nominal; fit coupon required')

# Base: separated center servo load path and annular printed bearing support.
base=box(-48,-48,0,96,96,5)
for x in (-30,30):
    for y in (-30,30):base=base.cut(cyl(2.2,8,x,y,-1))
for x in (-24,24):
    for y in (-15,15):base=base.cut(cyl(1.7,8,x,y,-1))
add('BasePlate',base,note='4x M4 clearance on provisional 60mm square; verify MOR-X')
ped=box(-27,-20,5,54,40,43).cut(box(-21,-10.5,4,42,21,46))
for x in (-24,24):
    for y in (-15,15):ped=ped.cut(cyl(1.7,45,x,y,4))
add('YawServoCradle',ped)
add('YawServo',box(-20.35,-9.85,5,40.7,19.7,42.9),kind='purchased_envelope',color=(.25,.25,.28),note='Body envelope; yaw shaft location requires measurement')
add('YawBearingLower',cyl(34,5,0,0,48).cut(cyl(23,5,0,0,48)),note='Printed thrust ring; PTFE washer between faces; not ball bearing')
add('ThrustWasher',cyl(34,.5,0,0,53).cut(cyl(23,.5,0,0,53)),kind='purchased_envelope',color=(.8,.8,.8))
turn=cyl(36,5,0,0,53.5)
for x in (-16,16):
    for y in (-18,18):turn=turn.cut(cyl(1.7,7,x,y,53))
turn=turn.cut(cyl(4,7,0,0,53))
turn=turn.fuse(box(34,-3,54,9,6,4))
add('YawTurntable',turn)
# Stops are bolt-on adjustable blocks; contact alignment requires bench calibration.
for side in (-1,1):add('YawStop'+str(side).replace('-','M'),box(-3,side*44-3,48,6,6,12),note='Yaw lug hits near 82deg; software limit 80deg; mount using final measured housing screw positions')

H=P['shoulder_height_mm'];L1=P['upper_mm'];L2=P['forearm_mm']
q=P['home_deg'];s=q[1];e=s+q[2];w=e+q[3]
S=loc(z=H);U=loc(z=H,pitch=s)
ex=L1*math.cos(math.radians(s));ez=H+L1*math.sin(math.radians(s))
E=loc(ex,0,ez,pitch=s);F=loc(ex,0,ez,pitch=e)
wx=ex+L2*math.cos(math.radians(e));wz=ez+L2*math.sin(math.radians(e))
W=loc(wx,0,wz,pitch=e);T=loc(wx,0,wz,pitch=w)

# Fixed shoulder cheeks around 40mm span. Left plate has adjustable ear slots.
for side in (-1,1):
    y=-25 if side<0 else 22
    sh=box(-36,y,58.5,52,4,H-58.5).fuse(cyl(18,4,0,y,H,(0,1,0)))
    sh=sh.fuse(box(-20,y if side<0 else 14,58.5,40,12,4))
    for xx in (-16,16):sh=sh.cut(cyl(1.7,8,xx,side*18,57))
    if side<0:
        sh=sh.cut(box(-32,y-1,H-10.5,43,6,21))
        for x in (-35,14):sh=slot_y(sh,x,H,6,1.7)
    else:sh=hole_y(sh,0,H,8.15)
    add('ShoulderCheek'+('L' if side<0 else 'R'),sh)
servo_standard('ShoulderServo',S,y=-67.9);horn('ShoulderHorn',U,-21)
bearing('ShoulderBearing',S,22)
add('ShoulderIdlerPin',cyl(2.5,12,0,15,0,(0,1,0)),U,'purchased_envelope',(.7,.7,.7),'5mm steel pin, retain axially; measured washers/retainers required')
for label,y in [('L',-19),('R',15)]:add('UpperRail'+label,rail(L1,y,P['rail_thickness_mm'],P['rail_height_mm'],P['rail_web_mm']),U)
for x in (9,L1-26):
    spacer=box(x-3,-15,-7,6,30,14)
    for z in (-5,5):spacer=hole_y(spacer,x,z)
    add('UpperSpacer'+str(int(x)),spacer,U)
servo_standard('ElbowServo',E,y=-66.9);horn('ElbowHorn',F,-14)
for side in (-1,1):
    y=-24 if side<0 else 19
    mount=box(-37,y,-16,55,4,32)
    if side<0:
        mount=mount.cut(box(-32,y-1,-10.5,43,6,21))
        for x in (-35,15):mount=slot_y(mount,x,0,4)
    else:mount=hole_y(mount,0,0,8.15)
    for x in (-20,-10):mount=hole_y(mount,x,12)
    add('ElbowMount'+('L' if side<0 else 'R'),mount,E)
bearing('ElbowBearing',E,19)
add('ElbowIdlerPin',cyl(2.5,16,0,8,0,(0,1,0)),F,'purchased_envelope',(.7,.7,.7),'5mm steel pin, retain axially')
for label,y in [('L',-12),('R',8)]:add('ForearmRail'+label,rail(L2,y,P['rail_thickness_mm'],P['rail_height_mm'],P['rail_web_mm']),F)
for x in (9,L2-26):
    sp=box(x-3,-8,-7,6,16,14)
    for z in (-5,5):sp=hole_y(sp,x,z)
    add('ForeSpacer'+str(int(x)),sp,F)
servo_micro('WristServo',W,y=-44);horn('WristHorn',T,-8)
for side in (-1,1):
    y=-16 if side<0 else 12
    mount=box(-23,y,-12,35,3,24)
    if side<0:mount=mount.cut(box(-16,y-1,-6.7,24,5,13.4))
    else:mount=hole_y(mount,0,0,2.65)
    for x in (-20,9):mount=slot_y(mount,x,9,3)
    add('WristMount'+('L' if side<0 else 'R'),mount,W)
yoke=box(-5,-6,-5,23,12,10).cut(cyl(2.65,30,0,-15,0,(0,1,0)))
yoke=yoke.fuse(box(16,-6,3,2,12,12))
for y in (-6,6):yoke=yoke.fuse(cyl(3.5,12,22,y,0))
yoke=yoke.fuse(box(16,-9,12,27,18,3))
cradle=box(16,-9,15,27,18,4).cut(box(18,-6.5,14,23,13,6))
yoke=yoke.fuse(cradle)
for y in (-6,6):yoke=yoke.cut(cyl(1.7,30,22,y,-6))
add('WristOutputYoke',yoke,T,note='Integrated gripper servo cradle; palm attaches below with two captive M3 screws')
add('WristIdlerPin',cyl(2.5,9,0,6,0,(0,1,0)),T,'purchased_envelope',(.7,.7,.7),'5mm short steel pin; retain with washer; clearance bushing in printed wrist support')

# Quick-change plate: two captive screws; no unsupported snap-latch claim.
palm=box(18,-24,-4,20,48,4)
for y in (-6,6):palm=palm.cut(cyl(1.7,8,22,y,-6))
for x in (29,34):
    palm=palm.cut(box(x-1.7,-22,-5,3.4,44,6))
add('QuickChangeGripperPalm',palm,T,note='Two M3 captive attachment screws; paired guide slots; test sliding clearance')
add('GripperServo',box(18,-6.1,19,22.8,12.2,28.5),T,'purchased_envelope',(.25,.25,.28),'MG90S vertical spindle; output shaft position UNVERIFIED')
spool=cyl(10.25,5,28,0,48).cut(cyl(2,5,28,0,48))
add('TendonSpool',spool,T,note='10.25mm nominal pitch radius; 70deg gives 12.52mm takeup each jaw; supplied horn interface MEASURE')
for side in (-1,1):
    yy=side*17
    car=box(26,yy-3,0,12,6,5)
    for x in (29,34):car=car.cut(cyl(1.7,7,x,yy,-1))
    finger=box(38,yy-3,0,12,6,10)
    # pad socket and FSR relief on one jaw; pad flex gives modest adaptation.
    inner_y=yy-4.5 if side>0 else yy-2
    finger=finger.cut(box(39,inner_y,2,10,6.5,6))
    add('JawCarriage'+('L' if side<0 else 'R'),car.fuse(finger),T,note='Integrated finger and sliding carriage; silicone contact pad projects inward 1.5mm; spring compliance must be bench verified')
    add('CompliantPad'+('L' if side<0 else 'R'),box(39,inner_y,2,10,6.5,6),T,'purchased_envelope',(.9,.55,.2),'Silicone pad with 5mm active-area FSR provision; actual sensor footprint/tail routing MEASURE')
    # Tendon routing symbolic cylinder segments, not contact simulation.
    a=V(28,side*10.8,50);b=V(32,side*13,50);c=V(32,yy,5.5)
    tendon=Part.makeCylinder(.35,(b-a).Length,a,b-a).fuse(Part.makeCylinder(.35,(c-b).Length,b,c-b))
    add('Tendon'+('L' if side<0 else 'R'),tendon,T,'reference',(.8,.2,.2),'Routing reference only; install smooth eyelets and independent 0.4N/mm spring each tendon')
    add('JawRetainer'+('L' if side<0 else 'R'),box(27,yy-4,-7,11,8,2),T,note='Captive M3 screws with spacers retain carriage; do not clamp sliding face')

# Counterbalance anchor rail and removable adjustable tab. Spring is optional, zero credit.
anchor=box(-8,29,H-5,16,4,40)
for z in (H+15,H+25,H+30):anchor=hole_y(anchor,0,z)
add('CounterbalanceAnchor',anchor,note='Optional experimental spring; +30mm anchor above shoulder, 25mm moving radius; zero payload credit')
tab=box(20,23,-5,12,4,10);tab=hole_y(tab,25,0)
add('CounterbalanceMovingTab',tab,U)
for i,(frame,x) in enumerate(((U,45),(F,40))):
    clip=box(x-5,21,-4,10,4,8).cut(box(x-3,20,-2,6,6,4))
    add('CableClip'+str(i),clip,frame,note='External service loop, 20mm minimum provisional bend radius; restrain away from pitch joints')

doc.recompute()
doc.saveAs(str(ROOT/'cad/MOR_ARM_RevA.FCStd'))
Part.export([o for _,o,_ in components],str(ROOT/'step/MOR_ARM_complete.step'))
# Exploded native document retains per-part names and prescribed offsets.
exp=A.newDocument('MOR_ARM_Exploded')
for i,(name,obj,kind) in enumerate(components):
    o=exp.addObject('PartDesign::Feature',name);exploded_shape=obj.Shape.copy()
    shift=V(0,(i%3-1)*45,(i//3)*4)
    exploded_shape.translate(shift);o.Shape=exploded_shape
exp.recompute();exp.saveAs(str(ROOT/'cad/MOR_ARM_Exploded.FCStd'))
result={'generator':'FreeCAD '+'.'.join(A.Version()[:3]),'pose_deg':q,'parts':records,
    'printed_mass_g_full_density':sum(r['mass_g_PETG_if_printed'] or 0 for r in records),
    'all_solids_valid':all(r['valid'] and r['solids']>0 for r in records),
    'release':'PROTOTYPE ONLY: purchased mounting offsets, mechanical continuity and motion collisions require review'}
(ROOT/'test_results/cad_validation.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k!='parts'},indent=2))
