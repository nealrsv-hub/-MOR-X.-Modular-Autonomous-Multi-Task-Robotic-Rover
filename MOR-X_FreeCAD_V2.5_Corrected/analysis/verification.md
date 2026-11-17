# V2.5 engineering acceptance

| Check | Result | Evidence |
|---|---|---|
| Rev B yaw and transitions | **CAD PASS** | 567 sampled arm movements, 1° sampling throughout ±80° yaw at three articulation states, no unintentional rigid overlap above 0.05 mm³. |
| Shoulder cheek connectivity | **CAD PASS** | One valid solid. Ø3 pin at six points retains the original adjustable slots. |
| Arm-to-rover and four saved poses | **CAD PASS** | Zero scored clashes and no invalid geometry among 234 tagged objects, including reference envelopes. Forty-five non-replaced original arm shape objects match the V2.4/reference alignment. |
| Shoulder 50 g horizontal stock arm | **FAIL** | 0.469 N·m vs 0.277 N·m provisional allowance. |
| Restricted stock-arm torque and raised-pin calculation | **ANALYTICAL PASS** | 50 g stow-to-home screen passes; straight elevated example starts at 54°. Raised-pin study peaks at 0.246 N·m. Physical suitability remains open. |
| Wheel orientation and nominal size | **CAD PASS** | Four Ø96 × 45 mm wheels with nine rollers and top X orientation. |
| Four shaft/coupler and nominal tool fits | **CAD PASS** | 6 mm nominal engagement, zero fit interference and four Ø4 approach gauges clear. |
| Physical coupler, bracket, wheel support and drivetrain | **NOT VERIFIED** | Exact motor SKU, radial rating, purchased coupler measurements and driver duty are pending. |
| Arm bridge and electronics packaging | **CAD PASS** | Four Ø9 bridge tool gauges pass; ARM regulator reserve, driver connector reserves and revised guard fit. |
| Static tipping | **ANALYTICAL PASS** | Minimum wheel-only margin 95.58 mm with 50 g in the forward stress case; no dynamic validation. |
| STEP reimport | **CAD PASS** | 227 valid solids in the complete assembly STEP. No invalid solids in the component and module STEP checks. |
| STL mesh integrity | **CAD PASS** | Ten closed STL meshes, including revised base, connected cheek and side guard. |
| Master desktop reopen | **CAD PASS** | Native FreeCAD 1.1.4 assembly opened from the V2.5 path with the revised model tree visible. |

[Static geometric evidence](validation.json) · [Yaw and pitch sweep evidence](collision_report.md) · [Open physical work](unresolved_physical_tests.md)
