"""Enumerate link rail cross-sections for the whole arm, with explicit exclusions."""
import sys,json,csv,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'mechanical'))
from analyze import torques,P

rows=[]
for thick,height,web in itertools.product((3.,4.,5.),(18.,20.,22.),(3.,4.,5.)):
    # Two rails per link. Non-rail assemblies remain constant. Baseline solid rails.
    factor=(2*web*height+(95-2*height)*2*web)/(95*height)
    # Exact rectangular approximation: end zones 2*20mm; window 55mm long.
    area=40*height+55*2*web
    area_fore=40*height+40*2*web
    upper=2*area*thick*1.27e-6+.020
    fore=2*area_fore*thick*1.27e-6+.014
    t=torques(upper=upper,fore=fore)
    I=2*thick*(height**3-(height-2*web)**3)/12
    stress=1.3*t[0]*1000*height/2/I*3
    deflection=1.3*2.2*95**3/(3*1400*I)
    feasible=stress<8 and deflection<.7 and thick>=4 and web>=4
    rows.append(dict(thickness_mm=thick,height_mm=height,web_mm=web,upper_kg=upper,fore_kg=fore,
        mass_kg=upper+fore,shoulder_Nm=t[0],stress_with_Kt3_MPa=stress,deflection_mm=deflection,feasible=feasible))
baseline_u=2*95*20*5*1.27e-6+.020;baseline_f=2*80*20*5*1.27e-6+.014
best=min((r for r in rows if r['feasible']),key=lambda r:r['mass_kg'])
with (ROOT/'optimization/design_space.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,rows[0]);writer.writeheader();writer.writerows(rows)
result={'method':'81-point exhaustive constrained search; analytical rail surrogate, not topology optimization',
 'baseline':{'upper_kg':baseline_u,'fore_kg':baseline_f,'shoulder_Nm':torques(upper=baseline_u,fore=baseline_f)[0]},
 'selected':best,'mass_reduction_pct':100*(1-best['mass_kg']/(baseline_u+baseline_f)),
 'shoulder_reduction_pct':100*(1-best['shoulder_Nm']/torques(upper=baseline_u,fore=baseline_f)[0]),
 'limitations':'No fastener, servo-fit, fatigue or spring optimization. CAD windows rounded; use CAD mass and FEA before release.'}
(ROOT/'optimization/results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
