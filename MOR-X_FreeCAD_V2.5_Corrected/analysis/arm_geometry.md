# X-ARM Rev B geometry correction

Coordinates on this page use the arm-base frame. Rev A and the V2.4 assembly were opened read-only for comparison. The four intentional BRep replacements are `ShoulderCheekL`, `BasePlate`, `YawStop1`, and `YawStopM1`. Rev B uses the original motion frames and nominal joint interfaces.

## Yaw interference and stop load path

FreeCAD reproduced the existing 1.357, 12.005 and 6.086 mm³ overlaps at +50°, +55° and +60°. At +55° the intersection spans approximately X −3.00 to +1.81, Y −43.83 to −41.00 and Z 58.50 to 60.00 mm. The bounding faces are the top of the stop and the underside and swept outer edge of the cheek's mounting flange. The yaw datum, mounting pitch and shoulder axis stay in their original locations. In Rev A the two stops are isolated blocks with no modeled attachment to the fixed structure.

| Correction considered | Evidence and choice |
|---|---|
| Limit the original part to a shorter sweep | Can avoid the known conflict but leaves the floating stop attachment and reduces reach. Keep as contingency if the Rev B stack requires more clearance in hardware. |
| Trim the two Rev A heads to Z57 | The isolated trial leaves 1.50 mm nominal to the cheek and approximately 1.17 mm to the rotating lug. The block still needs a verified fixed mounting path. |
| Use anchored low-profile stops | Selected. Each aluminium post bolts to the unchanged 96 × 96 mm footprint via two recessed fasteners. The tip ends at Z57; the upright ends at Z52.5. The minimum BRep gaps to the relevant cheek and lug are 1.50 and 1.484 mm respectively at integer yaw samples. |

Intentional lug-to-stop interference first exceeds 0.05 mm³ at ±82.3° with 0.1° samples beyond the verified ±80° CAD range. This gives an approximate 2.3° software-to-stop difference for the modeled geometry. The four new Ø3.3 mm holes are placed at X ±8 and Y ±41. Ø6.4 × 90° countersinks are machined or drilled from the underside. The original M4 60 mm square pattern is preserved. M3 × 0.5 tap holes in the stop are blind. Use a flat-head fastener that seats flush in the assembled base and gives 5 mm effective thread engagement without bottoming.

A bounded stop load illustrates the load path. Using 0.922 N·m from the Rev A nominal 4.8 V stall specification, a contact lever of 41 mm gives about 22.5 N. A 41 mm long rectangular upright of section 10 × 7 mm sees about 8 MPa nominal bending stress and 0.013 mm ideal deflection with E = 69 GPa. The load enters the post, its two screws, the countersunk base, and the rover mounting bridge. A 16 mm screw spacing implies roughly 58 N ideal fastener tension from that bending moment before preload. This calculation omits impact, cutout stress concentrations, screw flexibility and PETG creep. The mount and stop impact are **NOT VERIFIED** in hardware. Calibrate software limits from measured trigger and stop positions.

## Left shoulder cheek

The two original solids were a 4,947.6 mm³ lower bent-foot/servo mount and an 816.1 mm³ upper cap around the hardware window. Their minimum separation was 2.827 mm. The rectangular 43 × 21 mm servo opening plus the ear slots cut away the solid connection. Rev A supplied no hardware mounting the extra cap to the lower bracket on its own. The one-body plate was treated as a disconnected-body defect.

Rev B adds a 4 mm thick +X connecting web, short cap and foot overlaps, and a rear ear reinforcement. It preserves the old servo window, the 6 mm nominal slot travel and the two hole centers in the mounting foot. The resulting 7,149.5 mm³ geometry is one valid solid. Subtracting Rev B from Rev A finds zero volume loss from the original cheek, and Ø3.0 gauge cylinders clear the six slot locations tested. The forward slot has a nominal outer ligament of 4.3 mm. The rear slot still meets the servo opening on its inner end, so a suitable washer/clamp and verified hardware alignment remain important.

A 0.469 N·m illustrative shoulder moment shared at the 49 mm nominal ear spacing equates to a 9.6 N force couple. A 4.3 × 4 mm nominal ligament sees about 0.56 MPa average shear under that simplified transfer. This is a geometric/stiffness sanity check. Print orientation, clamp from the actual servo tabs, notch stress, lateral stiffness and cycle life require coupon and assembly tests. The STL has a broad face on the build plane, and printing requires the fabricator to choose support and orientation appropriate for the foot.

[FreeCAD geometry replay and gauge data](arm_geometry_audit.json) · [V2.4 failed evidence](baseline/arm_sweep.json) · [Rev B part drawings](../drawings/MOR-X_Drawing_Pack.pdf)
