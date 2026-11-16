# X-ARM V1 — engineering brief

**Mission:** Build a compact, manufacturable, modular robotic arm for the MOR-X autonomous rover.

**Budget ceiling:** ₹5,000 (initial planning); verify price and stock before ordering.  
**Geometry:** Base yaw, shoulder pitch, elbow pitch, wrist pitch, adaptive open/close gripper.  
**Initial target reach:** approximately 20–25 cm; **initial payload target:** 50 g.  
**Deadline from project planning:** prototype target 31 December 2026, not a guarantee of completion.

## Design priorities
- Torque margin under realistic joint loads, rather than choosing servos only by advertised stall torque.
- Low mass and center of gravity; transport stow position and mechanical stops.
- Repairable, FDM-printable modular links, with mounting tolerances checked against real components.
- Safe power distribution: servos should not be powered from a microcontroller's logic regulator.
- Joint calibration, bounded speed, timeout handling and documented actuator-off states.
- Versioned CAD, BOM, automated software tests and evidence-based validation.

## Analysis to perform
1. Estimate worst-case static shoulder and elbow torque with actual link masses and reach.
2. Verify voltage and peak-current capabilities of every planned power component.
3. Check joint interference, reachable workspace and stow/deploy collisions.
4. Validate wrist and gripper forces from actuator/linkage geometry.
5. Check rover chassis stability under projected arm payloads.
6. Compare simulations with analytical calculations and physical measurements.

No physical validation, FEA result, firmware compilation or simulated performance is claimed by this document.
