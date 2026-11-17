# Mecanum, shaft and driver confidence

**CAD PASS** for the nominal shaft, coupler, four drive mounts, and X-pattern. **NOT VERIFIED** for purchased shaft fit, motor continuous torque, wheel support rating, and drivetrain electrical operation. The four 96 × 45 mm wheels, 25GA-370 motor envelopes and two Vikram-453R6D boards remain selected.

Each modeled nominal Ø4 D-shaft has 6.0 mm engagement and zero positive fit interference. A Ø4 tool corridor clears all four mounts at |Y|=144 mm, centered within the 6 mm engagement region. This is a provisional set-screw location. Inspect the real set screw, flat depth, screw penetration, accessible rotation angle and axial retention method. The 3 mm folded mount has 29 mm nominal lower clearance, the shaft center is at Z48, and the inner wheel faces clear the rail by 9 mm. A thicker motor mounting face would consume shaft insertion length, so the 3 mm bracket was preserved. Its load path is the gearbox face, two face fasteners, folded flange, underside T-nuts and rail. Qualify bolt access, rigidity and fold fatigue.

## Drive load cases

The model uses 4.415 kg including a 50 g static load case, effective wheel radius 48 mm, 343 mm track and 254 mm wheelbase. It allows inertial and grade load transfer using the V2.5 CG. Mecanum force decomposition uses a 45° roller and assumed effective efficiencies of 0.70 forward, 0.58 sideways and 0.65 for spin. The floor and simultaneous motor duty determine the real forces. A 5° uphill sideways case includes a higher directional rolling loss, 0.07 versus 0.04 forward. Level spin uses 0.8 rad/s² angular acceleration and a uniform rectangular chassis inertia approximation.

| Scenario | Wheel torque N·m | ×1.5 screen N·m | Worst normal force N | Indicative maximum shaft radial/axial N | Gearbox-face moment N·m |
|---|---:|---:|---:|---:|---:|
| Forward, 5° slope | 0.165 | 0.248 | 12.66 | 13.12 / 3.45 | 0.453 |
| Sideways uphill, 5° slope | 0.238 | 0.356 | 14.27 | 15.11 / 4.95 | 0.521 |
| Level spin | 0.037 | 0.056 | 13.55 | 13.57 / 0.77 | 0.468 |

The wheel mid-plane is 34.5 mm outside the gearmotor's mounting face. The 2× radial screening case is approximately 30 N, applied at the same overhang, before shock and fatigue. The real bearing-to-wheel distance also depends on the internal bearing locations. The wheel load enters the rollers and wheel hub, passes through the coupling and shaft, and reaches the gearmotor's support bearings and plate. The shaft must also carry torque and axial retention. Add a separate bearing-supported hub or jackshaft if the vendor cannot substantiate radial and axial ratings at this overhang. A supported hub should carry the wheel loads into the bracket with a shaft coupling that transmits torque and tolerates misalignment. A bearing around a loosely retained coupler alone would leave axial restraint unresolved.

## Motor evidence and alternatives

The exact purchased motor suffix and torque/current curve are still missing. The generic Flux listing lists 60 rpm and Ø4 but a 25 mm shaft, compared with 10 mm in CAD. It gives stall torque and a stated 3 W with no rated torque or current point and lists EGP 500 out of stock. An IT-25GA370 datasheet has separate roughly 60 rpm windings with drastically different torque, speed and current, including rated 0.186 N·m at 46 rpm/0.20 A and another row with 0.785 N·m at 50 rpm/0.60 A. Their suffix and encoder configuration cannot be tied to the selected motor. These are comparison evidence only. [Flux listing](https://fluxelectronix.com/shop/25ga370-dc-gear-motor-with-encoder-60rpm-12vdc/) · [IT-25GA370 motor-family datasheet](https://aftabcdn.s3.amazonaws.com/aftab/%202748-91-4496/IT-25GA370.pdf)

| Candidate, 12 V | Source point | Estimated torque at 0.45 A* | Public unit list price | Engineering disposition |
|---|---|---:|---:|---|
| Selected 25GA-370 | 60 rpm nominal, 25 mm body, 4 mm shaft provisional | Unknown | Exact India quote pending | Keep in CAD. Obtain the SKU, duty curve and load rating. |
| Pololu #4867 MP 99:1 | 79 rpm unloaded, 0.157 N·m at 68 rpm and 0.28 A | 0.222 N·m | US$53.95 | Faster option for reduced loads. Below the forward 1.5× screen under this current estimate. 69 mm body/encoder and 12.5 mm shaft require mechanical fit review. |
| Pololu #4868 MP 172:1 | 46 rpm unloaded, 0.265 N·m at 39 rpm and 0.29 A | 0.363 N·m | US$53.95 | Better documented torque alternative. Very narrow margin over the lateral scenario. Expect reduced speed and recheck fit for the 71 mm body and 12.5 mm shaft. |

*Linear interpolation from the manufacturer's extrapolated stall values and 0.10 A no-load current. The manufacturer recommends at most 25% of 1.8 A stall current in ordinary operation and no more than 4 kgf·cm (0.392 N·m) applied continuously to the gearbox. These numbers screen candidates at a nominal 12 V. A 3S pack varies under duty, and real operation needs speed, temperature, shaft support and simultaneous driver measurements. Prices exclude taxes, freight and local sourcing. [Pololu 99:1 specifications](https://www.pololu.com/product/4867/specs) · [Pololu 172:1 specifications and load guidance](https://www.pololu.com/product/4868)

The board supplier specifies 6.5–45 V, up to 2 A continuous per channel and 3.6 A peak. The Pololu comparison's 0.45 A design point and 1.8 A theoretical stall sit below the board's advertised continuous number, but the user's selected motor has no verified currents. Compare measured current per channel and simultaneous two-channel temperature using the actual current-limit components and carrier. Record supply sag, fuse clearing, startup, encoder noise and deceleration energy in the final enclosure. The 8 side vents add opening area without establishing a thermal rating. [7Semi MD-10116](https://7semi.com/7semi-vikram-453r6d-45v-3-6a-drv8871-dual-channel-motor-driver-2-channel/) · [TI DRV8871 datasheet](https://www.ti.com/lit/ds/symlink/drv8871.pdf) · [WPILib mecanum kinematics](https://docs.wpilib.org/en/stable/docs/software/kinematics-and-odometry/mecanum-drive-kinematics.html)

[Calculated force and torque cases](engineering_screen.json) · [FreeCAD millimetre and tool gauges](validation.json)
