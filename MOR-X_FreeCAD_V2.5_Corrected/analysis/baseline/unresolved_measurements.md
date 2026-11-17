# Prototype measurements required

| Priority | Item | Measurements or evidence required | Decision affected |
|---|---|---|---|
| 1 | X-ARM shoulder | Continuous torque at the actual supply, duty and operating temperature. Rev A full reach screen 0.469 vs 0.277 N·m for 50 g. | Payload and permitted reach. |
| 1 | X-ARM yaw | Gap between left shoulder cheek and negative stop through the 50–60° interference range, stop preload, physical limits. Inspect disconnected shoulder cheek BRep against the actual intended part. | Resolve Rev A geometry and permitted yaw path. |
| 1 | Drive motor and wheel joint | Exact motor suffix, useful shaft length and flat, hub and coupler bore/depth, hex AF, bolt spacing/depth, shaft radial rating and gear backlash. | Update CAD before machining four mounts. |
| 1 | Motor/driver/power | Running and startup current, documented stall current, torque vs speed/current, two-channel enclosed thermal rise, LiPo discharge and protection, cutoff load rating and physical terminals. | Board suitability, fuse sizing and hardware isolation. |
| 2 | 2020 and bridge | Actual slot section, T-nut insertion method, corner bracket hole centers, alloy/temper, bolt bearing and rail wall thickness, M4 washer and tool access, arm base bolt pitch. | Joint load path and hole patterns. |
| 2 | Electronics boards | Actual ESP32/IMU/buck/monitor envelopes, connector exits and bend radii, standoff fastener lengths, arm BEC selection, EMI separation and service reach. | Wire harness, retention, thermal and service checks. |
| 2 | Ground and CG | Wheel load/deflection, finished module weights and wheel-scale CG, tyre tolerance, spindle stroke, preload and foot-pad grip. | Confirm static margins and running clearance. |
| 2 | LiPo battery | Pack body, wiring exit and bend sweep, XT60 projection, protection/retention strap thickness, local gap and accessible skid removal. | Battery tray and removable connector packaging. |
| 3 | Gifted FPV drone | Footprint in storage condition, mass and CG, props and antenna service clearance, restraint points and storage orientation. | Replace `MEASUREMENT_REQUIRED` box and size retention. |
| 3 | Wearables | Hand fit over glove, strap adjustment range, grip clearance, thumb travel, exact joystick, battery, charge module and strain-relief dimensions. | Mirrored enclosure and access geometry. |

## Staged bench evidence

Start with an aluminium offcut, one motor/bracket interface, a real coupler and an ESP32/driver/battery cross-section. Record caliper dimensions at three placements where practical, gauge the hole centers and test tool access. The first design freeze is blocked by the actual shaft engagement specification and interference at any nominal joint. The second stage measures current, temperature and wheel load on a restrained motor module. Separately, inspect the existing arm without load, fix the Rev A defects and verify continuous shoulder torque and safe yaw before full-reach testing. All tests here are planned. No motor, instrument or drone was operated.
