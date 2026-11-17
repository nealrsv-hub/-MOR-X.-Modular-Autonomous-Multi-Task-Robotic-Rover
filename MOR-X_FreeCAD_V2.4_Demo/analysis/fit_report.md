# MOR-X V2.4 CAD verification

FreeCAD 1.1.4 / Open CASCADE BRep. The +X axis points forward, +Y points left, and Z=0 is the nominal floor. CAD checks use the saved native files and the states listed below. Dimensions are millimetres.

| Check | Status | Result |
|---|---|---|
| Master opens and displays | PASS | Reopened in the native FreeCAD desktop with six named top-level modules. 233 tagged geometry objects including clearance references. No invalid or null shapes. |
| Rail frame and drive envelope | PASS | 360 × 280 frame, track center spacing 343, wheelbase 254 and 388 overall width. With the arm removed, the physical drive/frame footprint is 360 × 388. |
| Purchased wheel swept diameter and width in CAD | PASS | Each nominal CAD wheel is 96 swept diameter × 45 wide with nine rollers. Nominal ground contact is Z=0, with 9 mm from the inner wheel face to frame. Internal cheek and roller surface geometry approximates the purchased components. |
| Mecanum X-pattern | PASS | Top-view roller slopes for front-left, front-right, rear-left and rear-right are +, −, −, +. The axial and tangential components give 45° about the wheel axis. Supplier handedness markings require a bench orientation check. |
| Motor shaft and wheel coupler nominal fit | PASS | Four modeled Ø4 D shafts; 6.0 mm nominal overlap in the coupler bore, zero positive volume at the shaft/coupler and coupler/hub checks. |
| Purchased shaft, coupler and radial support | NOT VERIFIED | Measure usable D-flat and stickout, hex seat, screw retention and bearing load rating. The model uses a 10 mm shaft projection, a 6 mm AF hex and the internal gearbox bearings as the support path. |
| Nominal motor bracket pattern | PASS | Eight modeled Ø3.0 inspection cylinders clear the Ø3.3 holes across four mounts. Entry pilot is Ø9 in the model. |
| Purchased motor hole pattern | NOT VERIFIED | The 17 mm pitch, two-hole orientation, 8 mm nose and 60 + 8 mm motor/encoder stack are provisional. Check flange diameter, screw depth and driver access. |
| Original X-ARM reuse and nominal bridge fit | PASS | 49 original shape objects are integrated at their matching Rev A home transforms. All pass original-volume and world-bounds checks after removing the rover offset. The 96 × 96 × 5 base has four matching M4 gauge clearances on a 60 × 60 square. |
| Real arm base, preload and access | NOT VERIFIED | Measure actual holes and fastening stack. The rear bridge mounting row for the arm is 3 mm clear of the nearest crossmember edge along X. Check washer, nut and wrench access during the bridge fit trial. |
| New stationary interferences | PASS | No pair with >0.05 mm³ positive overlap in the home rover, or between the moving arm/stabilizers and the rover in stow and both saved extensions. Both controller packages pass the same envelope volume criterion. |
| Rev A shoulder cheek body integrity | FAIL | The authentic `ShoulderCheekL` shape contains two disconnected solids (4,948 mm³ and 816 mm³). Rev A geometry remains unchanged inside the rover. Confirm the real plate or repair the arm as a separate revision. |
| Arm sweep between saved views | FAIL | Three sampled internal yaw interferences of the existing left shoulder cheek and yaw stop between 50° and 60°. See the collision report. |
| Nominal ground clearance | PASS | 29 mm at the motor brackets, 4 mm above the 25 mm design target. Stabilizer pads are parked 52 mm above the floor. Deployed cases intentionally touch Z=0. Fastener-head protrusion and loaded tyre deflection remain unmeasured. |
| Electronics packaging | PASS | Two supplier STEP models on hole-derived supports. 6.5 mm vertical battery/strap-to-deck allowance and no non-driver obstruction in the two modeled connector clearance volumes. |
| Cables, electronics retention and thermal space | NOT VERIFIED | Connector angular exits, pigtails, service loops, strain relief, actual 15 mm bend radius, driver temperature and cutoff panel hardware need a bench fit. The arm supply regulator and harness remain an open packaging item. |
| Preliminary mass and CG | PASS | Model estimate 4.342 kg without drone or test payload. Static CG values persist in the analysis output. |
| Static tipping screen | PASS | Wheel-only minimum projected CG margin stays above 96 mm in the four modeled poses. See the assumptions and exclusions in the CG report. |
| Motor torque and driver compatibility | NOT VERIFIED | Modeled wheel demand is 0.165 N·m per drive, or 0.247 N·m with ×1.5 screening reserve. Purchased motor data and enclosed two-channel thermals are missing. |
| Arm load-path review | PASS | Four base holes transfer load into a 5 mm bridge spanning front crossmembers, then to the rails and wheel contact polygon. This is an inspection of the intended path. |
| Structural and arm actuation qualification | FAIL | Rev A full-reach 50 g model already exceeds its shoulder screening torque. Bridge joints, feet and drive brackets remain untested; the OpenMDAO screen is a linear beam proxy. |
| Drone storage / restraint fit | NOT VERIFIED | A 104 × 160 × 55 reservation fits the CAD tray. The professor’s drone envelope, mass, restraint points and service clearance have no measurements yet. |
| STEP and STL reimport | PASS | Full-assembly STEP reopens as 228 valid solids. All eight printable PETG and wearable concept STLs reopen as closed meshes. See the drawing pack for material and fit caveats. |

| Pose | Physical bounds L × W × H | Use |
|---|---:|---|
| Original home | 441.4 × 388.0 × 306.9 | Master presentation pose |
| Stow | 380.7 × 388.0 × 290.9 | Static packaging pose, stabilizers parked |
| Forward ext. | 512.3 × 388.0 × 244.3 | Static reach and tipping screen, stabilizers shown down |
| Lateral ext. | 372.2 × 418.4 × 244.3 | Static endpoint, stabilizers shown down; swept approach failed |

The envelopes exclude references such as the translucent FPV allocation. Four wheel contact centers are used for the support screen. The nominal drive model does not certify mobility on uneven floors or resolve axle bending.

The current electronics baseline uses an ESP32 for the rover. The Arduino Uno is not populated. The 7Semi board is listed at 43 × 35 × 14.35 mm and its downloadable solid measures 43 × 35 × 13.741 mm. Board-hole centers come from STEP. The design leaves space above the documented height. [7Semi board and mechanical files](https://7semi.com/7semi-vikram-453r6d-45v-3-6a-drv8871-dual-channel-motor-driver-2-channel/?setCurrencyId=1)

[Raw FreeCAD validation](validation.json) · [Original arm sweep](arm_sweep.json) · [Mecanum X convention](https://github.wpilib.org/allwpilib/docs/release/cpp/classfrc_1_1_mecanum_drive.html)
