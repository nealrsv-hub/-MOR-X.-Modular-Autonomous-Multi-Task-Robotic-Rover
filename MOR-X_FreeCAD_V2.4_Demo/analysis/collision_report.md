# Collision and motion review

The scripts run FreeCAD BRep `common` on candidates with intersecting bounding boxes. A reported clash requires volume greater than 0.05 mm³. Faces meeting without positive volume are allowed. Shapes retain the full original BRep placement chain. Vendor PCB internals are treated as a supplier assembly. Original arm internals were evaluated separately, excluding symbolic tendons. The sweep leaves the feet parked and uses piecewise linear joint-angle samples.

| Verification | Status | Results |
|---|---|---|
| Master physical assembly | PASS | Zero reported clashes and Boolean errors. |
| Stow, forward and lateral static interfaces | PASS | Zero reported new clashes or errors between X-ARM and the rover. |
| Rev A internal static overlaps at four saved poses | PASS | Zero reported solid overlaps at the saved poses. The left shoulder cheek still has a disconnected-solid defect. |
| Stow → home → forward → lateral sequence | FAIL | 45 samples with at most 5° increment per joint. No arm-to-rover intersections, but three existing arm-part intersections on positive yaw. |
| Continuous arm bounds including wires and fasteners | NOT VERIFIED | Discrete rigid BRep samples omit manual assembly variation, harness bends and motion between samples. |

| Yaw | Shoulder | Elbow | Wrist | Existing interfering pair | Volume mm³ |
|---:|---:|---:|---:|---|---:|
| 50° | 5° | 0° | −5° | `YawStopM1` with `ShoulderCheekL` | 1.357 |
| 55° | 5° | 0° | −5° | `YawStopM1` with `ShoulderCheekL` | 12.005 |
| 60° | 5° | 0° | −5° | `YawStopM1` with `ShoulderCheekL` | 6.086 |

The ±80° parameter is the Rev A nominal joint range. The lateral 80° file is a static packaging and stability case. Reaching it along the modeled yaw path would pass through the interference above. Rev A also reports **0.469 N·m screened shoulder demand versus 0.277 N·m screening allowance** for the horizontal 50 g case. Actuation qualification remains open.

The initial rover interferences corrected in V2.4 were adjacent illustrative rollers, the battery tray at the inner crossmembers, the spacers at the skid edge, stabilizer nuts touching the front crossmember, the driver B wiring allocation crossing the ESP32, and overlapping provisional wearable electronics.

[Static BRep results](validation.json) · [Raw 45-sample path results](arm_sweep.json)
