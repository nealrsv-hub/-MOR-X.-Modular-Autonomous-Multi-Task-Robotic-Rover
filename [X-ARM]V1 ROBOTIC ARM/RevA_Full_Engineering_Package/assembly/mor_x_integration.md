# MOR-X integration — provisional

No actual MOR-X CAD, code, pin allocation, wheelbase/track, battery capacity/discharge limit or mass/CG was present in the provided project folder. The parent folder was empty before this work. Existing generic WSL rover placeholders were identified in toolchain notes but were not treated as MOR-X measurements.

Mounting interface: 96 x 96 x 5mm base, four nominal 4.4mm holes on 60mm square. This is a parameterized proposed interface, not the rover's measured interface. Place near the center of the wheel support polygon on a rigid plate; weigh the complete assembled arm including electronics and all wiring. Model servo side overhang and cable loop in the chassis clearance check. Do not drill the rover from this provisional pattern.

With rover at rest, total center of mass is sum(m_i r_i)/sum(m_i), including battery, arm, carried load and attachment offset. For each support-polygon edge, compute signed gravitational restoring moment and require at least 1.5 ratio to arm/payload overturning moment. On a slope include CG height times tan(slope); acceleration adds m*a*h. Arm-only horizontal shoulder moment is not itself the complete rover overturning moment: add yaw-base position offset and every component relative to the chosen edge. The illustrative 100mm-edge calculation in engineering.json assumes centered rover CG and is NOT a MOR-X acceptance result.

Electrical: reserve a separately fused arm branch from a verified 2S pack. Sum actual rover motor start/jam current and arm demand; no manipulation while driving in initial trials. The Uno cannot power arm servos. Ground must remain shared even if actuator power is cut. Logic supply availability must be established, not assumed from the existing LM2596.

UART host protocol: Uno hardware UART is D1 TX and D0 RX, which conflicts with its USB serial. No actual existing pins were changed. Use a documented host multiplexer/source selector, or revise the rover firmware after its pin map is supplied. Laptop and Uno must not drive the same RX simultaneously. The present firmware is one serial endpoint, not a live laptop-to-Uno bridge.

Host should issue PING and a fresh ROVER_STATIONARY 1 at 250ms intervals only when motor command is zero and an independent motion check says stopped. A stale stationary assertion times out in 1000ms; loss of heartbeat latches HOLD. Before commanding rover drive: arm STOW confirmed, transport restraint secured, payload removed, arm branch disabled. Arm CLEAR/ARM must not occur while driving.

Required user measurements for integration: chassis CAD/photo dimension sketch; mass and CG estimate; support polygon and wheel clearance; proposed mounting transform; battery chemistry/capacity/C rating; existing electronics schematic and Uno sketch; measured servo/horn drawings. Until these exist, wheel/sensor collision, rover stability and shared power tests are NOT RUN.
