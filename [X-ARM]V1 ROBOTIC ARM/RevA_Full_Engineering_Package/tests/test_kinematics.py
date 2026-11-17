import sys,math,random
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'control'))
from kinematics import fk,ik,points,validate,trajectory,clearance_screen,P

def test_known_pose():
    q=[0,90,0,0];assert fk(q)==pytest.approx([0,0,310,90],abs=1e-8)
def test_fk_ik_roundtrip():
    rng=random.Random(817);checked=0
    for _ in range(2000):
        q=[rng.uniform(-75,75),rng.uniform(10,120),rng.uniform(-130,-2),rng.uniform(-75,75)]
        x,y,z,p=fk(q)
        if x*math.cos(math.radians(q[0]))+y*math.sin(math.radians(q[0]))<1:continue
        assert ik(x,y,z,p)==pytest.approx(q,abs=1e-6);checked+=1
    assert checked>1000
@pytest.mark.parametrize('xyz',[(999,0,100,0),(0,0,100,0),(math.nan,0,100,0),(1,0,85,180)])
def test_unreachable(xyz):
    with pytest.raises(ValueError):ik(*xyz)
@pytest.mark.parametrize('q',[[81,60,-50,0],[0,0,-50,0],[0,60,-136,0],[0,60,-50,86],[0,60,-50,0,71],[0,60,float('inf'),0]])
def test_limits(q):
    with pytest.raises(ValueError):validate(q)
def test_trajectory_dynamics_and_stow():
    samples=trajectory(P['home_deg'],P['stow_deg'],1)
    assert samples[0][1]==P['home_deg'];assert samples[-1][1]==P['stow_deg']
    velocities=[]
    for (t,a),(u,b) in zip(samples,samples[1:]):
        assert clearance_screen(b)
        velocities.append([(y-x)/(u-t) for x,y in zip(a,b)])
    assert max(abs(v) for row in velocities for v in row)<=20.01
    dt=samples[1][0]-samples[0][0]
    assert max(abs(b-a)/dt for v,w in zip(velocities,velocities[1:]) for a,b in zip(v,w))<=40.1
def test_extended_boundary():
    q=[0,5,0,0];assert ik(*fk(q))==pytest.approx(q,abs=1e-5)
def test_reject_floor():assert not clearance_screen([0,5,-90,0])
