import json,sys,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def test_parametric_dimensions_match_firmware():
    p=json.loads((ROOT/'mechanical/parameters.json').read_text())
    assert [p[k] for k in ('upper_mm','forearm_mm','tool_mm','shoulder_height_mm')]==[95,80,50,85]
    assert p['home_deg']==[0,75,-85,10,0] and p['stow_deg']==[0,110,-130,20,0]
def test_firmware_ships_locked():
    sketch=(ROOT/'firmware/mor_arm/mor_arm.ino').read_text()
    assert 'CALIBRATION_VERIFIED=false' in sketch
def test_cad_outputs_exist_and_are_valid():
    report=json.loads((ROOT/'test_results/cad_validation.json').read_text())
    assert report['all_solids_valid']
    for part in report['parts']:
        if part['kind']=='printed':
            assert (ROOT/'stl'/(part['name']+'.stl')).stat().st_size>100
            assert (ROOT/'step'/(part['name']+'.step')).stat().st_size>100
    assert (ROOT/'cad/MOR_ARM_RevA.FCStd').stat().st_size>1000
def test_no_overlap_home_and_sampled_stow():
    assert json.loads((ROOT/'test_results/cad_interference.json').read_text())['status']=='PASS'
    assert json.loads((ROOT/'test_results/cad_motion.json').read_text())['status']=='PASS'
    assert json.loads((ROOT/'test_results/gripper_clearance.json').read_text())['status']=='PASS'
def test_simulation_equilibrium_consistent():
    result=json.loads((ROOT/'test_results/mujoco_results.json').read_text())
    assert result['max_static_difference_Nm']<1e-6
def test_full_reach_payload_failure_is_preserved():
    result=json.loads((ROOT/'test_results/engineering.json').read_text())
    assert result['screen_pass']==[False,True,True]
    assert not result['hardware_payload_validated']
def test_bom_math_does_not_hide_overrun():
    rows=list(csv.DictReader((ROOT/'bom/bom.csv').open()))
    for r in rows:assert float(r['quantity'])*float(r['unit_INR'])==float(r['subtotal_INR'])
    assert sum(float(r['subtotal_INR']) for r in rows)>5000
def test_sequence_fixture_matches_documented_program():
    assert (ROOT/'control/pick_place_commands.txt').read_text().splitlines()==json.loads((ROOT/'control/pick_place.json').read_text())['sequence']
def test_both_rail_fea_solutions():
    for file in ('fea_results.json','fea_forearm_results.json'):
        report=json.loads((ROOT/'test_results'/file).read_text())
        assert report['convergence_status']=='PASS'
        assert all(r['solver_returncode']==0 and r['stress_screen']=='PASS' for r in report['results'])
