# V2.5 collision and kinematics verification

**CAD PASS for the sampled movements.** FreeCAD screened X-ARM rigid BReps through −80° to +80° yaw in 1° steps at stow, home and forward-extension pitch. It also sampled the stow → home → forward pitch sequences at −80°, 0° and +80° yaw with at most 5° change per joint. Across 567 samples, no unintended positive intersection exceeded 0.05 mm³. The four saved stationary rover poses also report zero new overlaps.

| Sweep | Angular resolution | Samples | Interference events >0.05 mm³ |
|---|---:|---:|---:|
| Full yaw with stow articulation | 1° | 161 | 0 |
| Full yaw with home articulation | 1° | 161 | 0 |
| Full yaw with forward articulation | 1° | 161 | 0 |
| Stow through home to forward, at yaw −80° | ≤5° per joint | 28 | 0 |
| Stow through home to forward, at yaw 0° | ≤5° per joint | 28 | 0 |
| Stow through home to forward, at yaw +80° | ≤5° per joint | 28 | 0 |

This is discrete verification. Symbolic tendons, flexible cables, manufacturing tolerances, later fasteners and deflection are outside the rigid test. The combined sweep does not cover every simultaneous multi-joint configuration. Intentional overtravel stop engagement appears at ±82.3° under the stated 0.1° BRep contact threshold. Guard physical calibration and both servo/hard-stop end positions are **NOT VERIFIED**. Near-horizontal operation remains constrained by the separate shoulder load screen.

[Raw V2.5 samples and result](arm_sweep.json) · [Original failed samples](baseline/arm_sweep.json) · [Root cause, clearances and contact replay](arm_geometry.md)
