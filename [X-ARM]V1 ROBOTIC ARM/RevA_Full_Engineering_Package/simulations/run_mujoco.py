"""Articulated approximate-mass digital prototype, NOT calibrated hardware twin.
Generates MJCF, checks inverse dynamics, runs unloaded motion and gripper.
Payload rigidly attached for torque test; no fabricated successful grasp.
"""
from pathlib import Path
import sys,json,math,csv
import numpy as np
import mujoco
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'control'),str(ROOT/'mechanical')]
from kinematics import P,trajectory,fk
from analyze import torques

XML='''<mujoco model="MOR_ARM_RevA_approximate">
 <compiler angle="degree" autolimits="true"/>
 <option timestep="0.002" gravity="0 0 -9.80665" integrator="implicitfast"/>
 <default><joint damping="0.04" armature="0.00002"/><geom friction="0.4 0.01 0.001" rgba="0.1 0.65 0.7 1"/></default>
 <worldbody><light pos="0 0 1"/>
  <geom name="floor" type="plane" size="1 1 .01" rgba=".2 .2 .22 1"/>
  <geom name="mount_envelope" type="box" pos="0 0 .025" size=".048 .048 .025" rgba=".35 .35 .35 1"/>
  <body name="yaw" pos="0 0 .085"><joint name="yaw" axis="0 0 1" range="-80 80"/>
   <inertial mass=".12" pos="0 0 0" diaginertia=".00008 .00008 .00008"/>
   <body name="upper"><joint name="shoulder" axis="0 -1 0" range="5 125"/>
    <inertial mass=".045" pos=".0475 0 0" diaginertia=".000006 .00004 .00004"/>
    <geom name="upper_shape" type="capsule" fromto=".014 0 0 .081 0 0" size=".012" mass="0"/>
    <body name="elbow_motor" pos=".095 0 0"><inertial mass=".055" pos="0 0 0" diaginertia=".000012 .000012 .000012"/>
     <body name="forearm"><joint name="elbow" axis="0 -1 0" range="-135 0"/>
      <inertial mass=".032" pos=".04 0 0" diaginertia=".000004 .000018 .000018"/>
      <geom name="fore_shape" type="capsule" fromto=".012 0 0 .068 0 0" size=".009" mass="0"/>
      <body name="wrist_motor" pos=".08 0 0"><inertial mass=".014" pos="0 0 0" diaginertia=".000002 .000002 .000002"/>
       <body name="tool"><joint name="wrist" axis="0 -1 0" range="-85 85"/>
        <inertial mass=".038" pos=".025 0 0" diaginertia=".000004 .00001 .00001"/>
        <geom name="palm" type="box" pos=".015 0 0" size=".01 .022 .004" mass="0"/>
        <body name="left_jaw" pos=".025 .018 0"><joint name="grip" type="slide" axis="0 -1 0" range="0 .014"/>
         <inertial mass=".001" pos="0 0 0" diaginertia=".0000001 .0000001 .0000001"/>
         <geom name="left_pad" type="box" pos=".0125 0 0" size=".0125 .003 .006" mass="0"/>
        </body>
        <body name="right_jaw" pos=".025 -.018 0"><joint name="grip_follower" type="slide" axis="0 1 0" range="0 .014"/>
         <inertial mass=".001" pos="0 0 0" diaginertia=".0000001 .0000001 .0000001"/>
         <geom name="right_pad" type="box" pos=".0125 0 0" size=".0125 .003 .006" mass="0"/>
        </body>
        <body name="payload" pos=".05 0 0"><inertial mass=".05" pos="0 0 0" diaginertia=".000001 .000001 .000001"/></body>
        <site name="tcp" pos=".05 0 0" size=".003"/>
       </body>
      </body>
     </body>
    </body>
   </body>
  </body>
  <body name="test_object" pos=".18 .08 .012"><freejoint/><geom type="box" size=".01 .01 .012" mass=".05" rgba=".9 .5 .1 1"/></body>
 </worldbody>
 <equality><joint joint1="grip_follower" joint2="grip" polycoef="0 1 0 0 0"/></equality>
 <actuator>
  <position name="yaw_servo" joint="yaw" kp="8" kv=".25" ctrlrange="-80 80" forcerange="-.2765 .2765"/>
  <position name="shoulder_servo" joint="shoulder" kp="12" kv=".35" ctrlrange="-180 180" forcerange="-.2765 .2765"/>
  <position name="elbow_servo" joint="elbow" kp="8" kv=".22" ctrlrange="-180 180" forcerange="-.2765 .2765"/>
  <position name="wrist_servo" joint="wrist" kp="3" kv=".06" ctrlrange="-180 180" forcerange="-.0529 .0529"/>
  <position name="grip_servo" joint="grip" kp="200" kv="2" ctrlrange="0 .014" forcerange="-2.4 2.4"/>
 </actuator>
</mujoco>'''
# MJCF actuator ctrlrange is in radians/metres regardless of compiler angle.
XML=XML.replace('ctrlrange="-80 80"','ctrlrange="-1.396264 1.396264"').replace('ctrlrange="-180 180"','ctrlrange="-3.141593 3.141593"')
XML=XML.replace('.018 0','.0155 0').replace('-.018 0','-.0155 0').replace('0 .014','0 .0125')
# Mass allocation and COM are shared with calculations; two 1g jaws sit at 25mm.
XML=XML.replace('mass=".045" pos=".0475 0 0"',f'mass="{P["upper_structure_kg"]}" pos="{P["upper_com_mm"]/1000} 0 0"')
XML=XML.replace('mass=".032" pos=".04 0 0"',f'mass="{P["forearm_structure_kg"]}" pos="{P["forearm_com_mm"]/1000} 0 0"')
tool_com=(P['tool_kg']*P['tool_com_mm']/1000-.002*.025)/(P['tool_kg']-.002)
XML=XML.replace('mass=".038" pos=".025 0 0"',f'mass="{P["tool_kg"]-.002}" pos="{tool_com} 0 0"')
(ROOT/'simulations/mor_arm.xml').write_text(XML)
m=mujoco.MjModel.from_xml_string(XML);d=mujoco.MjData(m)
# Horizontal statics: temporarily zero constraints and disable contacts to avoid limit force at shoulder=0.
saved=m.opt.disableflags;m.opt.disableflags=int(mujoco.mjtDisableBit.mjDSBL_CONSTRAINT)
d.qpos[:6]=0;mujoco.mj_forward(m,d);d.qacc[:]=0;mujoco.mj_inverse(m,d)
inverse=d.qfrc_inverse[:4].copy();expected=np.array(torques())
error=np.max(np.abs(inverse[1:4]-expected));assert error<1e-6,(inverse,expected)
m.opt.disableflags=saved
home=np.radians(P['home_deg'][:4]);d.qpos[:4]=home;d.qvel[:]=0
mujoco.mj_forward(m,d)
assert np.max(np.abs(d.site('tcp').xpos*1000-np.array(fk(P['home_deg'])[:3])))<1e-6
rows=[];max_contacts=0;max_tracking=0.;sat=0
# Motion follows torque-limited servos. No ideal qpos overwrite during integration.
sequence=[P['home_deg'],P['stow_deg'],P['home_deg'],[30,75,-85,10,70],[30,75,-85,10,0],P['home_deg']]
for start,end in zip(sequence,sequence[1:]):
    samples=trajectory(start,end,3,dt=.02)
    for _,q in samples:
        desired=np.radians(q[:4]);d.ctrl[:4]=desired;d.ctrl[4]=q[4]/70*.0125
        for _ in range(10):mujoco.mj_step(m,d)
        err=float(np.max(np.abs(d.qpos[:4]-desired)))
        max_tracking=max(max_tracking,err);max_contacts=max(max_contacts,d.ncon)
        sat+=int(any(abs(d.actuator_force[i])>=m.actuator_forcerange[i,1]*.999 for i in range(4)))
        rows.append([d.time,*d.qpos[:6],*d.actuator_force[:5],err,d.ncon])
assert np.isfinite(d.qpos).all()
with (ROOT/'test_results/mujoco_trajectory.csv').open('w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['t_s','yaw_rad','shoulder_rad','elbow_rad','wrist_rad','jaw_m','follower_m','yaw_Nm','shoulder_Nm','elbow_Nm','wrist_Nm','grip_N','max_error_rad','contacts']);writer.writerows(rows)
result={'tool':'MuJoCo '+mujoco.__version__,'simulated_seconds':float(d.time),'static_inverse_Nm':inverse.tolist(),
 'analytical_pitch_Nm':expected.tolist(),'max_static_difference_Nm':float(error),'statics_status':'PASS',
 'finite_dynamics_status':'PASS','max_tracking_error_deg':math.degrees(max_tracking),'saturated_sample_count':sat,
 'max_contact_count_including_object_floor':max_contacts,'tracking_threshold_deg':8,
 'tracking_status':'PASS' if math.degrees(max_tracking)<8 else 'FAIL',
 'pick_place_status':'NOT_RUN physical grasp; scripted arm/gripper cycle only, payload attached as point mass',
 'limitations':'Simplified collision capsules, explicit mass allocations, equal jaw constraint ignores series spring adaptation. No servo gearbox/backlash/thermal/electrical model. Fixed base is not rover stability validation.'}
(ROOT/'test_results/mujoco_results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
