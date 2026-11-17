# Motor torque, driver current and power

**NOT VERIFIED.** The exact 12 V 60 rpm encoder motor’s rated current, startup current, stall current, usable output torque and rated radial shaft load were not available. Similar 25GA-370 variants have different ratios, windings, encoder geometry and load ratings.

## Force model

Use `F = m × (a + g × (sin θ + Crr × cos θ))`. Divide `F × r` by `4 × η × cos 45°` to estimate per-wheel torque. This load model uses a 4.392 kg mass, 48 mm effective radius, a 5° grade, 0.30 m/s² acceleration, 0.04 rolling resistance and 0.70 effective drive efficiency. All four wheels share load. The model gives **6.787 N** at the chassis and **0.165 N·m per wheel**. A ×1.5 allowance raises the screening requirement to **0.247 N·m per wheel**. The no-slip 60 rpm wheel-edge speed is about 0.30 m/s. Traction, brush losses, high roller resistance and wheel loading vary with surface and direction.

## Electrical check

Two Vikram-453R6D boards supply four separate channels. The manufacturer lists 6.5–45 V motor supply and up to 2 A continuous per channel, with 3.6 A peak. Nominal 11.1 V and 12.6 V at a typical 3S full charge lie in the board supply range. Continuous current capability depends on board temperature and both channels operating inside the enclosure. A 3.6 A peak rating does not establish acceptable startup, sustained current or jam behaviour. Verify the board's actual current-limit setting, motor transient currents, thermal rise, LiPo sag, fuse coordination and load disconnect rating. [7Semi MD-10116 specifications](https://7semi.com/7semi-vikram-453r6d-45v-3-6a-drv8871-dual-channel-motor-driver-2-channel/?setCurrencyId=1) · [TI DRV8871 datasheet](https://www.ti.com/lit/ds/symlink/drv8871.pdf)

The ESP32 and LM2596 occupy logic-side envelopes. Design an independent regulated arm power branch after measuring the Rev A servo surge and duty. Fuse battery branches and select an actuator cutoff with a suitable DC interrupt rating. Verify the motor PWM safe state and recovery after cutoff and BMS/supply sag before actuating.

## Prototype bench gates

1. Obtain the exact motor SKU, supplier curve and maximum radial force at the shaft extension. Confirm that the torque requirement can be met across the intended loaded speed range. A nominal unloaded rpm is not a loaded point.
2. Use one supported drive and a current-limited test supply. Establish no-load and duty-point current, loaded speed and motor/driver temperature. Characterize startup with current and time on each board. Derive stall or jam current from approved supplier data or a supervised current-limited short-duration protocol with vendor limits.
3. Repeat the duty cycle with both channels active in the enclosure. Record initial ambient, current, winding/board temperature and stop conditions. Accept only if temperatures, motor current and per-board limits remain within the exact documented ratings.
4. Inspect the key flat, setscrew contact and housing shaft support after the wheel-load check. Evaluate an outboard support or alternate motor if the rating is inadequate. Phase-test the four wheels off the ground, then measure loaded forward and lateral draw on the intended floor.
