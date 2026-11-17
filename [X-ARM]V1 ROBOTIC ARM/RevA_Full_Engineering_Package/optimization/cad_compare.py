"""Compare final rail geometry against same interface, solid 5x20mm rail baseline."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
namespace={'__file__':str(ROOT/'cad/build_freecad.py')}
source=(ROOT/'cad/build_freecad.py').read_text().split('# Base:')[0]
exec(compile(source,'build_freecad_definitions','exec'),namespace)
rail=namespace['rail'];P=namespace['P']
rows=[]
for name,L,y in [('upper',95,15),('forearm',80,8)]:
    baseline=rail(L,y,5,20,10);selected=rail(L,y,4,18,4)
    rows.append({'link':name,'baseline_pair_g':baseline.Volume*.00127*2,'selected_pair_g':selected.Volume*.00127*2,
      'mass_reduction_pct':100*(1-selected.Volume/baseline.Volume)})
out={'method':'FreeCAD exact solid volumes, final bracket-interface reinforcement present in both; baseline solid 5x20 rails, selected windowed 4x18 rails','links':rows,
 'limitations':'Only rail pair geometry reduction. Other arm parts, servos and fasteners unchanged; no total-arm percentage claimed.'}
(ROOT/'optimization/cad_comparison.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
