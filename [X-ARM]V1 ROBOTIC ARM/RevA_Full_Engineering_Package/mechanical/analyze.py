"""Auditable quasi-static screening; no measured servo rating is inferred."""
from pathlib import Path
import sys,json,math,csv
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'control'))
from kinematics import P
G=9.80665

def torques(payload=.05,upper=None,fore=None):
    a=P['upper_mm']/1000;b=P['forearm_mm']/1000;c=P['tool_mm']/1000
    u=P['upper_structure_kg'] if upper is None else upper
    f=P['forearm_structure_kg'] if fore is None else fore
    e=P['elbow_motor_kg'];w=P['wrist_motor_kg'];t=P['tool_kg']
    uc=P['upper_com_mm']/1000;fc=P['forearm_com_mm']/1000;tc=P['tool_com_mm']/1000
    shoulder=G*(u*uc+e*a+f*(a+fc)+w*(a+b)+t*(a+b+tc)+payload*(a+b+c))
    elbow=G*(f*fc+w*b+t*(b+tc)+payload*(b+c))
    wrist=G*(t*tc+payload*c)
    return [shoulder,elbow,wrist]

def spring_torque(deg):
    # Anchor above pivot, moving attachment at +25 mm along upper arm.
    # parameters store signed downward anchor for legacy drawing; explicitly override here.
    th=math.radians(deg);r=.025;az=.030
    x,z=r*math.cos(th),r*math.sin(th)
    length=math.hypot(x,az-z)
    tension=max(0.,P['spring_k_N_per_mm_ASSUMPTION']*1000*(length-.028))
    return tension*x*az/length if length else 0.

def main():
    rows=[]
    for payload in (0,.025,.05,.075,.1):
        ts=torques(payload)
        rows.append({'payload_kg':payload,'shoulder_Nm':ts[0],'elbow_Nm':ts[1],'wrist_Nm':ts[2]})
    with (ROOT/'test_results/load_sensitivity.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
    static=torques();dynamic=[1.3*v for v in static]
    limits=[P['standard_stall_Nm_at_4v8']*.3]*2+[P['micro_stall_Nm_at_4v8']*.3]
    # Bending: two side rails, loaded about local Y. Holes/windows require FEA.
    I=2*P['rail_thickness_mm']*P['rail_height_mm']**3/12
    load=G*(P['elbow_motor_kg']+P['forearm_structure_kg']+P['wrist_motor_kg']+P['tool_kg']+.05)*1.3
    L=P['upper_mm'];E=P['material']['E_MPa']
    sigma=dynamic[0]*1000*(P['rail_height_mm']/2)/I
    delta=load*L**3/(3*E*I)
    # Grip two equal contacts; 0.4 N/mm series spring reaches 1.2N at 3mm.
    grip_normal=1.2;mu=.4;grip_payload=2*mu*grip_normal/G
    result={'assumptions':'horizontal extension; lumped allocations include wiring/hardware; 1.3 dynamic multiplier is screening, not inverse dynamics; 30% stall is unverified design screen',
      'reach_mm':L+P['forearm_mm']+P['tool_mm'],'static_Nm':static,'screen_dynamic_Nm':dynamic,
      'provisional_continuous_Nm':limits,'screen_pass':[a<=b for a,b in zip(dynamic,limits)],
      'spring_at_horizontal_Nm':spring_torque(0),'spring_credit_in_rating':False,
      'upper_full_section_I_mm4':I,'upper_nominal_stress_MPa':sigma,'upper_point_load_deflection_mm':delta,
      'stress_with_Kt_3_MPa':3*sigma,'nominal_SF_with_Kt3':P['material']['design_allowable_MPa']/(3*sigma),
      'bearing_moment_couple_N_at_40mm':dynamic[0]/.04,'grip_normal_each_N':grip_normal,'grip_friction_payload_kg':grip_payload,
      'grip_margin_50g':grip_payload/.05,'grip_servo_torque_Nm':2*grip_normal*.01025/.6,
      'jaw_nominal_opening_mm':25.0,'jaw_takeup_each_at_70deg_mm':10.25*math.radians(70),
      'worst_supply_current_A_assumed':3*2.5+2*.8,'normal_current_A_unverified':3.,
      'supply_W_at_5V_peak':(3*2.5+2*.8)*5,'battery_A_at_6v4_85pct':(3*2.5+2*.8)*5/(6.4*.85),
      'UBEC_loss_W_at_15W_85pct':15*(1/.85-1),
      'rover_stability':'NOT_RUN: missing actual mass, CG, support polygon, mounting location',
      'min_rover_mass_kg_example_only_100mm_edge':1.5*static[0]/(G*.100),
      'thermal':'NOT_RUN: no winding resistance/thermal model or measurements; qualify 5s hold/20s rest initially',
      'hardware_payload_validated':False}
    (ROOT/'test_results/engineering.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
