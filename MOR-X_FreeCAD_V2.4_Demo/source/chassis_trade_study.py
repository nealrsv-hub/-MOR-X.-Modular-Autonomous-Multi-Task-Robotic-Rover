"""Run in the installed WSL OpenMDAO environment after FreeCAD validation."""
from math import cos, radians, sin, sqrt
from pathlib import Path
import csv
import json

import openmdao.api as om

ROOT = Path(__file__).resolve().parents[1]
P = json.loads((ROOT / 'source/parameters.json').read_text())
U, D = P['assumptions'], P['design']
RESULTS = json.loads((ROOT / 'analysis/validation.json').read_text())
BASE = RESULTS['forward']
BASE_T = D['arm_bridge_t']

BASIS = RESULTS['home']['trade_study_basis']
SPAN_MM = 90
LOAD_N = 60
E_MPA = 69000
SECTION_WIDTH_MM = 96
REVIEW_DEFLECTION_LIMIT_MM = .035


class ChassisScreen(om.ExplicitComponent):
    def setup(self):
        self.add_input('thickness_mm', val=5.)
        self.add_input('cover_mass_saved_kg', val=0.)
        for name in ('mass_kg', 'deflection_mm', 'stiffness_ratio', 'stock_cost_delta_INR', 'front_margin_mm', 'wheel_torque_Nm'):
            self.add_output(name, val=1.)
        self.declare_partials('*', '*', method='fd')

    def compute(self, inputs, outputs):
        t = inputs['thickness_mm'][0]
        saved_cover = inputs['cover_mass_saved_kg'][0]
        delta_bridge = BASIS['net_bridge_area_mm2'] * (t - BASE_T) * 2.70e-6
        mass = BASE['mass_kg'] + delta_bridge - saved_cover
        inertia = SECTION_WIDTH_MM * t ** 3 / 12
        center_x = (BASE['mass_kg'] * BASE['cg_mm'][0] + delta_bridge * BASIS['bridge_cg_x_mm']
                    - saved_cover * BASIS['cover_cg_x_mm']) / mass
        grade = radians(U['grade_deg'])
        required_force = mass * (U['acceleration_m_s2'] + 9.80665 * (sin(grade) + U['rolling_resistance'] * cos(grade)))
        outputs['mass_kg'] = mass
        outputs['deflection_mm'] = LOAD_N * SPAN_MM ** 3 / (48 * E_MPA * inertia)
        outputs['stiffness_ratio'] = (t / BASE_T) ** 3
        outputs['stock_cost_delta_INR'] = (delta_bridge * U['aluminium_price_inr_per_kg_scenario']
                                          - saved_cover * U['petg_price_inr_per_kg_scenario'])
        outputs['front_margin_mm'] = D['wheel_station_x'] - center_x
        outputs['wheel_torque_Nm'] = required_force * (P['source_verified']['wheel_diameter'] / 2000) / (4 * U['traction_efficiency'] * U['mecanum_force_factor'])


def main():
    problem = om.Problem(reports=False)
    problem.model.add_subsystem('screen', ChassisScreen(), promotes=['*'])
    problem.model.add_design_var('thickness_mm', lower=3, upper=6)
    problem.model.add_constraint('deflection_mm', upper=REVIEW_DEFLECTION_LIMIT_MM, scaler=30)
    problem.model.add_objective('mass_kg')
    problem.driver = om.ScipyOptimizeDriver(optimizer='SLSQP', tol=1e-9, disp=False)
    problem.setup()
    problem.run_driver()
    opt = float(problem.get_val('thickness_mm')[0])

    rows = []
    for name, t, saved in [('Compact 3 mm bridge', 3, 0), ('Built demo geometry 5 mm', 5, 0),
                           ('Reinforced 6 mm bridge', 6, 0), ('Lightened lid and 4 mm bridge', 4, .20 * BASIS['cover_mass_kg']),
                           ('Continuous minimum screen', opt, 0)]:
        problem.set_val('thickness_mm', t)
        problem.set_val('cover_mass_saved_kg', saved)
        problem.run_model()
        row = {'case': name, 'bridge_mm': round(t, 4), 'estimated_ground_clearance_mm': RESULTS['home']['nonrolling_ground_clearance_mm']}
        for k in ('mass_kg', 'deflection_mm', 'stiffness_ratio', 'stock_cost_delta_INR', 'front_margin_mm', 'wheel_torque_Nm'):
            row[k] = round(float(problem.get_val(k)[0]), 6)
        row['deflection_proxy_pass'] = row['deflection_mm'] <= REVIEW_DEFLECTION_LIMIT_MM
        rows.append(row)
    path = ROOT / 'analysis/chassis_trade_study.csv'
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f'OpenMDAO SLSQP bridge minimum {opt:.4f} mm. {path}')


if __name__ == '__main__':
    main()
