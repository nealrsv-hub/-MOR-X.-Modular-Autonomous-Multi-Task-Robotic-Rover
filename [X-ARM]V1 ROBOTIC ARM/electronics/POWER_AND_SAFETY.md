# Electrical architecture and safety checklist

**Proposed architecture, not a wiring diagram approved for hardware use.**

- Keep logic and servo power within their component ratings.
- Use a separate, properly specified power supply/converter for actuator peak-current demand.
- Establish a common ground between controller and actuator command interfaces where required.
- Account for all stall currents and transient loading; do not size the power source only for idle current.
- Add appropriately rated protection, wiring, strain relief and an accessible stop/isolation method.
- Confirm how signal levels interface with each servo/sensor.
- Test without an attached payload first; verify brownout, timeout and abnormal-load behavior.
- Never move physical servos from uploaded code without explicit testing authorization.

Supply sizing, connector and fuse selection remain **to be calculated and verified**.
