"""Deterministic shoulder / mecanum screening; no hardware input or output."""
import csv
import json
from math import cos, hypot, pi, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = json.loads((ROOT / 'source/parameters.json').read_text())
U, D, S = (P[key] for key in ('assumptions', 'design', 'source_verified'))
ARM = ROOT.parent / P['provenance']['arm_original']
if not ARM.is_file():
    ARM = ROOT.parent / Path(*Path(P['provenance']['arm_original']).parts[1:])
A = json.loads((ARM.parent.parent / 'mechanical/parameters.json').read_text())
G = 9.80665
S1, S2 = A['standard_stall_Nm_at_4v8'] * .30, A['micro_stall_Nm_at_4v8'] * .30
EXTRA = .30


def gravity(angles, payload, light=False, moving_kit=False):
    s, e, w = (radians(a) for a in angles)
    a, b, c = (A[key] / 1000 for key in ('upper_mm', 'forearm_mm', 'tool_mm'))
    cu, cf, ct = (A[key] / 1000 for key in ('upper_com_mm', 'forearm_com_mm', 'tool_com_mm'))
    u, me, f, mw, mt = (A[key] for key in ('upper_structure_kg', 'elbow_motor_kg', 'forearm_structure_kg', 'wrist_motor_kg', 'tool_kg'))
    if light:
        u *= .75
        f *= .75
    seg = ((s, [(u, cu), (me + f + mw + mt + payload, a), (.008 if moving_kit else 0, .025)]),
           (s + e, [(f, cf), (mw + mt + payload, b)]), (s + e + w, [(mt, ct), (payload, c)]))
    tx = [G * cos(angle) * sum(m * d for m,d in terms) for angle,terms in seg]
    potential = sum(G * sin(angle) * sum(m*d for m,d in terms) for angle,terms in seg)
    return [sum(tx), sum(tx[1:]), tx[2]], potential


def spring(deg, k, l0, anchor_x=0, anchor_z=30):
    # Existing link-pin positions, projected to a common bracket plane. k in N/mm.
    s = radians(deg)
    x, z = 25 * cos(s), 25 * sin(s)
    length = hypot(anchor_x - x, anchor_z - z)
    stretch = max(length - l0, 0)
    force = k * stretch
    return force * ((anchor_z*x - anchor_x*z)/length) / 1000, force, .5*k*stretch**2/1000, length


def evaluate(q, payload, candidate=None, light=False):
    static, ep = gravity(q, payload, light=light, moving_kit=candidate is not None)
    trim = spring(q[0], *candidate) if candidate else (0, 0, 0, 0)
    screen = [abs(static[0]-trim[0]) + EXTRA * abs(static[0])] + [(1+EXTRA)*abs(v) for v in static[1:]]
    return {'shoulder_deg':q[0], 'elbow_deg':q[1], 'wrist_deg':q[2], 'payload_g':payload*1000,
            'gravity_shoulder_Nm':static[0], 'gravity_elbow_Nm':static[1], 'gravity_wrist_Nm':static[2],
            'spring_relief_Nm':trim[0], 'spring_force_N':trim[1], 'spring_energy_J':trim[2], 'pin_spacing_mm': trim[3],
            'shoulder_screen_Nm':screen[0], 'elbow_screen_Nm':screen[1], 'wrist_screen_Nm':screen[2],
            'assembly_potential_J_rel_datum':ep, 'passes_all_provisional_screens':all(v<=l for v,l in zip(screen,(S1,S1,S2)))}


def route():
    q0, q1, q2 = ([*P['provenance'][n][1:4]] for n in ('arm_stow','arm_original_pose','arm_front_extension'))
    return [[a+(b-a)*i/70 for a,b in zip(start,end)] for start,end in ((q0,q1),(q1,q2)) for i in range(71)]


def shoulder():
    path = route()
    # Search free lengths and rates for the smallest force meeting the CAD-pose route at 50 g.
    points = []
    for k_int in range(20, 131, 2):
        for l0 in range(20, 35):
            k = k_int / 100
            rows = [evaluate(q,.05,(k,l0)) for q in path]
            if all(row['passes_all_provisional_screens'] for row in rows):
                points.append((max(row['spring_force_N'] for row in rows), k, l0,
                               max(row['shoulder_screen_Nm'] for row in rows)))
    winner = min(points) if points else None
    selected = (winner[1], winner[2]) if winner else (1.0,28)
    # Fit a guarded extension spring with a higher fixed pin. Require at least 10%
    # residual margin to the provisional shoulder limit and cap pull at 15 N.
    offset = []
    spans = [35,40,45,50,55,60]
    for az in spans:
        for l0 in (28,30,32,34,36,38):
            for ki in range(20,61,5):
                cfg = (ki/100,l0,0,az)
                evidence = [evaluate(q,.05,cfg) for q in path]
                force = max(v['spring_force_N'] for v in evidence)
                screen = max(v['shoulder_screen_Nm'] for v in evidence)
                if force <= 15 and screen <= .9*S1 and all(v['passes_all_provisional_screens'] for v in evidence):
                    offset.append((az,force,l0,ki/100,screen,evidence))
    az, pull, l0, k, demand, offset_samples = min(offset, key=lambda row: row[:5])
    offset_cfg = (k,l0,0,az)
    compare = []
    reference = {'horizontal reference':(0,0,0), 'forward CAD':(5,0,-5), 'folded stow':(110,-130,20),
                 'home':(75,-85,10), 'straight elevated':(55,0,0)}
    for name, pose in reference.items():
        for option, cfg, light in [('stock',None,False),('Rev A spring',(0.30,28),False),
                                   ('Stiffer stock-pin spring',selected,False),('Raised-pin concept',offset_cfg,False),
                                   ('25% lighter links',None,True)]:
            compare.append({'pose':name,'option':option,**evaluate(pose,.05,cfg,light)})
    unrestricted = [ang for ang in range(5,86) if evaluate((ang,0,0),.05)['passes_all_provisional_screens']]
    distance = 225*cos(radians(min(unrestricted))) if unrestricted else None
    max_payload = {}
    for name,q in reference.items():
        accepted = [g for g in range(0,101) if evaluate(q,g/1000)['passes_all_provisional_screens']]
        max_payload[name] = max(accepted) if accepted else None
    safe_stow_home = all(evaluate(q,.05)['passes_all_provisional_screens'] for q in path[:71])
    no_spring_first_exceed = next((evaluate(q,.05) for q in path if not evaluate(q,.05)['passes_all_provisional_screens']), None)
    header = ['pose','option',*list(evaluate((0,0,0),.05))]
    with (ROOT/'analysis/shoulder_torque_cases.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=header)
        writer.writeheader()
        writer.writerows(compare)
    sample = [evaluate(q,.05,selected) for q in path]
    return {'limits_Nm':[S1,S1,S2], 'horizontal_no_payload':evaluate((0,0,0),0),
            'preload_candidate_feasible_count':len(points), 'selected_spring_k_N_mm':selected[0],
            'selected_free_pin_spacing_mm':selected[1], 'candidate_path_max_force_N':max(v['spring_force_N'] for v in sample),
            'candidate_path_max_energy_J':max(v['spring_energy_J'] for v in sample),
            'candidate_path_max_shoulder_Nm':max(v['shoulder_screen_Nm'] for v in sample),
            'candidate_path_pin_spacing_mm':[min(v['pin_spacing_mm'] for v in sample),max(v['pin_spacing_mm'] for v in sample)],
            'candidate_path_passes_provisional_limits':all(v['passes_all_provisional_screens'] for v in sample),
            'raised_pin_concept':{'anchor_relative_to_shoulder_x_z_mm':[0,az], 'rate_N_per_mm':k, 'free_eye_spacing_mm':l0,
                                  'max_screen_shoulder_Nm':demand, 'max_force_N':pull,
                                  'max_spring_energy_J':max(row['spring_energy_J'] for row in offset_samples),
                                  'eye_separation_mm':[min(v['pin_spacing_mm'] for v in offset_samples),max(v['pin_spacing_mm'] for v in offset_samples)],
                                  'assumed_added_kg':.040,'assumed_moving_kg':.008,
                                  'status':'ANALYTICAL CANDIDATE; new bracket, coil/hook travel and bench checks pending'},
            'unsprung_min_straight_elevation_deg_50g':min(unrestricted) if unrestricted else None,
            'unsprung_straight_max_horizontal_projection_mm_50g': distance, 'max_unsprung_payload_g_by_pose_0_to_100g':max_payload,
            'stock_50g_stow_to_home_passes':safe_stow_home, 'stock_50g_first_transition_exceed':no_spring_first_exceed,
            'spring_kit_mass_kg_estimate':.025,'representative_cases':compare}


def drive():
    p = json.loads((ROOT/'analysis/validation.json').read_text())
    r = S['wheel_diameter']/2000
    m = p['forward']['mass_kg']
    x,y,z = (a/1000 for a in p['forward']['cg_mm'])
    a,b = D['wheel_station_x']/1000, (D['frame_xy'][1]/2+D['wheel_inner_gap']+S['wheel_width']/2)/1000
    grav, grade = m*G, radians(U['grade_deg'])
    yaw_lever = (a+b)*U['mecanum_force_factor']
    inertia = m*((2*a)**2+(2*b)**2)/12
    screens = [('forward 5° grade',U['acceleration_m_s2'],0,grade,.04,.70,0),
               ('sideways uphill 5°',0,U['acceleration_m_s2'],grade,.07,.58,0),
               ('spin on level',(0),0,0,.04,.65,.8)]
    data = []
    for name, ax, ay, deg, crr, eta, alpha in screens:
        f = m*(hypot(ax,ay) + G*(sin(deg)+crr*cos(deg)))
        if alpha:
            yaw_torque = inertia*alpha+crr*grav*hypot(a,b)
            torque = yaw_torque*r/(4*eta*yaw_lever)
        else:
            torque = f*r/(4*eta*U['mecanum_force_factor'])
        xx = x-z*(ax/G + (sin(deg) if ax else 0))
        yy = y-z*(ay/G + (sin(deg) if ay else 0))
        normal = {key: grav*cos(deg)/4*(1+sx*xx/a)*(1+sy*yy/b)
                  for key,sx,sy in [('FL',1,1),('FR',1,-1),('RL',-1,1),('RR',-1,-1)]}
        projected = torque/r
        lateral_wheel_est = projected # 45° force decomposition, approximate axial component
        radial = hypot(max(normal.values()),projected)
        overhang = p['home']['wheels']['FrontLeft']['bearing_face_to_wheel_midplane_mm']/1000
        data.append({'case':name,'torque_Nm_per_wheel':torque,'with_1_5_margin_Nm':torque*1.5,
                     'normal_reactions_N':normal,'max_shaft_radial_N':radial,'indicative_shaft_axial_N':lateral_wheel_est,
                     'overhung_face_moment_Nm':radial*overhang,'proof_case_2x_radial_N':2*radial})
    return {'mass_with_payload_kg':m,'wheelbase_mm':2*a*1000,'track_centers_mm':2*b*1000,'cases':data}


if __name__ == '__main__':
    result = {'shoulder':shoulder(),'drive':drive()}
    (ROOT/'analysis/engineering_screen.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result['shoulder'].items() if k != 'representative_cases'},indent=2))
    print(json.dumps(result['drive'],indent=2))
