"""Shared FreeCAD primitives and the authenticated Rev A frame convention."""
import hashlib
import json
import math
from pathlib import Path

import FreeCAD as App
import Import
import Part
from FreeCAD import Vector as V

ROOT = Path(__file__).resolve().parents[1]
P = json.loads((ROOT / 'source/parameters.json').read_text(encoding='utf-8'))
D, S, U, PROV = (P[key] for key in ('design', 'source_verified', 'assumptions', 'provenance'))
COLORS = {'aluminium': (.64, .72, .77), 'arm': (.12, .61, .64), 'orange': (.95, .38, .10),
          'dark': (.15, .21, .25), 'wire': (.94, .66, .17)}
DENSITY = {'Aluminium': 2.70e-6, 'PETG': 1.27e-6, 'Steel': 7.85e-6}


def box(x, y, z, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, V(x, y, z))


def cyl(r, length, x, y, z, axis=(0, 0, 1)):
    return Part.makeCylinder(r, length, V(x, y, z), V(*axis))


def fuse(shapes):
    return shapes[0].multiFuse(shapes[1:]).removeSplitter()


def drilled_plate(x, y, z, dx, dy, dz, holes):
    blank = box(x, y, z, dx, dy, dz)
    tools = [cyl(d/2, dz+2, hx, hy, z-1) for hx, hy, d in holes]
    return blank.cut(tools).removeSplitter() if tools else blank


def placement(x=0, y=0, z=0, pitch=0, yaw=0):
    return App.Placement(V(x, y, z), App.Rotation(V(0, 0, 1), yaw).multiply(App.Rotation(V(0, 1, 0), -pitch)))


def arm_frames(q, p):
    yaw, shoulder, elbow, wrist, _ = q
    H, L1, L2 = (p[k] for k in ('shoulder_height_mm', 'upper_mm', 'forearm_mm'))
    e, w = shoulder + elbow, shoulder + elbow + wrist
    ex, ez = L1 * math.cos(math.radians(shoulder)), H + L1 * math.sin(math.radians(shoulder))
    wx, wz = ex + L2 * math.cos(math.radians(e)), ez + L2 * math.sin(math.radians(e))
    yaw_frame = placement(yaw=yaw)
    local = {'base': placement(), 'yaw': placement(), 'shoulder': placement(z=H), 'upper': placement(z=H, pitch=shoulder),
             'elbow': placement(ex, 0, ez, shoulder), 'fore': placement(ex, 0, ez, e), 'wrist': placement(wx, 0, wz, e),
             'tool': placement(wx, 0, wz, w)}
    return {key: yaw_frame.multiply(frame) if key != 'base' else frame for key, frame in local.items()}


def export_step(objects, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    Import.export(objects, str(path))


def original_arm_source(override=None):
    relative = Path(PROV['arm_original'])
    choices = (Path(override),) if override is not None else (ROOT.parent / relative, ROOT.parent / Path(*relative.parts[1:]))
    for choice in choices:
        if choice.is_file():
            path = choice.resolve()
            if hashlib.sha256(path.read_bytes()).hexdigest() != PROV['arm_original_sha256']:
                raise ValueError('Authentic Rev A FreeCAD input hash differs from the documented source.')
            return path
    raise FileNotFoundError('Expected the original L1ARM.V1.FCStd beside the staging folder or --arm-source.')
