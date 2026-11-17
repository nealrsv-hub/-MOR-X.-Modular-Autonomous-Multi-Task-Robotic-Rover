"""MOR-ARM geometric model. Millimetres/degrees at public boundary.
Positive pitch raises +X toward +Z. Limits are NOT collision certification.
"""
from pathlib import Path
import json
import math

ROOT = Path(__file__).resolve().parents[1]
P = json.loads((ROOT / 'mechanical/parameters.json').read_text())
L1, L2, L3, H = (P[k] for k in ('upper_mm','forearm_mm','tool_mm','shoulder_height_mm'))
LIMITS = P['limits_deg']

def validate(q):
    if len(q) not in (4,5) or any(not math.isfinite(v) for v in q):
        raise ValueError('NONFINITE_OR_LENGTH')
    if any(not lo <= v <= hi for v,(lo,hi) in zip(q,LIMITS)):
        raise ValueError('LIMIT')

def points(q):
    validate(q)
    yaw, s, e, w = map(math.radians,q[:4])
    r,z = 0.0,H
    result=[(0.,0.,z)]
    for length,angle in zip((L1,L2,L3),(s,s+e,s+e+w)):
        r += length*math.cos(angle)
        z += length*math.sin(angle)
        result.append((r*math.cos(yaw),r*math.sin(yaw),z))
    return result

def fk(q):
    return (*points(q)[-1],sum(q[1:4]))

def ik(x,y,z,pitch):
    if any(not math.isfinite(v) for v in (x,y,z,pitch)):
        raise ValueError('NONFINITE')
    radius=math.hypot(x,y)
    if radius < 1e-6:
        raise ValueError('YAW_SINGULAR')
    yaw=math.degrees(math.atan2(y,x))
    phi=math.radians(pitch)
    a=radius-L3*math.cos(phi)
    b=z-H-L3*math.sin(phi)
    c=(a*a+b*b-L1*L1-L2*L2)/(2*L1*L2)
    if c < -1-1e-9 or c > 1+1e-9:
        raise ValueError('UNREACHABLE')
    e=-math.acos(max(-1.,min(1.,c)))
    s=math.atan2(b,a)-math.atan2(L2*math.sin(e),L1+L2*math.cos(e))
    q=[yaw,math.degrees(s),math.degrees(e),pitch-math.degrees(s+e)]
    validate(q)
    if max(abs(u-v) for u,v in zip(fk(q),(x,y,z,pitch)))>1e-5:
        raise ValueError('BRANCH')
    return q

def smoothstep(u):
    u=max(0.,min(1.,u))
    return u*u*(3-2*u)

def trajectory(start,end,duration_s,dt=0.02):
    validate(start); validate(end)
    if len(start)!=len(end) or not math.isfinite(duration_s) or duration_s<=0 or dt<=0:
        raise ValueError('DURATION')
    # Cubic interpolation peak speed = 1.5*delta/T; accel = 6*delta/T^2.
    delta=max(abs(a-b) for a,b in zip(start,end))
    duration_s=max(duration_s,1.5*delta/20.,math.sqrt(6*delta/40.))
    n=math.ceil(duration_s/dt)
    return [(i*duration_s/n,[a+(b-a)*smoothstep(i/n) for a,b in zip(start,end)]) for i in range(n+1)]

def clearance_screen(q):
    """Conservative skeleton check only: floor and torso exclusion, no servo solids."""
    pts=points(q)
    for i in range(1,4):
        a,b=pts[i-1],pts[i]
        for k in range(21):
            v=[a[j]+(b[j]-a[j])*k/20 for j in range(3)]
            if v[2]<30:
                return False
            if i>1 and math.hypot(v[0],v[1])<32 and v[2]<70:
                return False
    return True
