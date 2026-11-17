# V2.4 to V2.5 design comparison

| Area | V2.4 baseline | V2.5 correction and evidence |
|---|---|---|
| X-ARM yaw | +50°, +55° and +60° intercepted the left cheek with a floating stop. | Both stops attach to the original base footprint through four recessed screws. Revised head and upright clear the rotating arm. See exact sweep and stop contact evidence. |
| Left shoulder cheek | Two solids separated by 2.827 mm. | Added front web and rear ear reinforcement. One valid solid. Original servo opening and drilled datums retained. |
| Arm power | 50 g horizontal limit failed and regulator was unallocated. | Raised-pin spring study reduces calculated shoulder demand to 0.246 N·m worst case. Current hardware retains a reduced theoretical envelope and has a 48 × 20 × 14 mm regulator reservation. |
| Arm base and access | At least one arm bolt row had only 3 mm free to a 2020 member edge. | Arm center shifted 2 mm forward to X110. Rows at X80 and X140 each have 5 mm to a crossmember edge. Four Ø9 socket envelope tests clear. The 5 mm bridge, 60 mm pitch and rail fasteners remain compatible. |
| Cooling and cables | Roof vents with existing motor and encoder routes. | Eight side slots provide 736 mm² nominal additional opening area. The moved regulator reserve clears all physical and existing envelope shapes above the overlap tolerance. Thermal/EMI and guard stiffness await testing. |
| Drivetrain | V2.4 CAD 6 mm shaft engagement, no tool path gauge. | Set-screw access now has a Ø4 mm approach gauge. Reference pressure calculations include the 34.5 mm overhang and direction-specific corner loading; the exact hardware still needs vendor evidence. |
| Frame and battery | 360 × 280 extrusion footprint, 388 mm width across tyres, 254 mm wheelbase and 29 mm clearance; removable skid. | Dimensions retained. Battery access remains through the skid. The model retains 6.5 mm above the strap stack; tool access and physical harness strain relief are pending. |
| Stability, 50 g forward stress case | 4.392 kg and 96.32 mm nearest wheel margin. | 4.415 kg and 95.58 mm. The nominal margin decreased by 0.74 mm with the extra hardware and shift. |
| Printing and service | Baseline provisional 3D-print parts. | The cheek mesh is laid on the broad face. A physically separated servo mount is replaced by one part. Countersink creep, stop threads, minimum walls and process variation require coupons. Standard screws and original modular interfaces support service access. |

For arm mount placement the two inner-facing clearances are `(x − 30) − 75` and `145 − (x + 30)` mm, as derived from the original crossmembers. Their minimum is largest at X110, where both are 5 mm. The arm geometry and motor branch changes preserve the 1,680 mm of net aluminium extrusion in the original cut schedule. The chosen bridge thickness remains 5 mm without adding chassis area.

[Original validation](baseline/validation.json) · [V2.5 validation](validation.json) · [V2.5 raw sweep](arm_sweep.json)
