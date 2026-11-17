# Electrical design — 5V servo bus, separate 5V logic

Status: wiring architecture ready for review; exact UBEC procurement, PCB/layout, fuse coordination and physical verification remain open. Do not energize from these documents alone. No hardware was connected or firmware flashed.

```mermaid
flowchart LR
 B[2S battery: 8.4V full, planned stop 6.4V] --> F[10A input fuse near pack]
 F --> S[DC-rated physical actuator cutoff]
 S --> U[Original 2-6S UBEC, 5V, at least 10A]
 U --> D[Servo distribution terminals]
 D --> Q[3 positional MG996R + 2 positional MG90S]
 D --- C[2200uF 10V low ESR + 100nF]
 B --> LF[0.5A logic branch fuse]
 LF --> L[Separate verified 5V buck, at least 0.5A]
 L --> N[Nano 5V logic]
 N -->|D3 D5 D6 D9 D10, series 1k| Q
 G[Star ground at power distribution] --- N
 G --- U
 G --- B
 N ---|A0| R[FSR to 5V, 10k to ground, 100nF filter]
 S -. NC auxiliary contact to D2 .-> N
 X[MOR-X Uno host] <-->|5V UART, common GND, one host at a time| N
```

Servo supply NEVER passes through Nano, Uno, a breadboard or a single thin servo lead. Use 18AWG copper main feed, short star branches and connectors rated for the protected current; branches to standard servos sized at least 3A. Run signal/ground together, separate from noisy motor wiring. At 9.1A through 0.5m total 18AWG copper (~0.0105ohm), drop ~0.096V and wire heat ~0.87W; actual connectors add resistance. Check rail at servo under load.

Original Hobbywing 10A 2–6S accepts 6–25.2V and offers 5V. Thus an intended 6.4–8.4V 2S operating window is nominally compatible. Battery chemistry, BMS/discharge limit, connector rating and minimum voltage remain unverified. Similar-name **3–14S HV** regulators are incompatible with 2S; **6V-only minimum-output V2/Car** variants are not drop-in 5V parts. Verify label/manual and output with a meter before attaching any servo. The existing LM2596 is not allocated or approved for servo current.

## Pins and connectors

| Nano pin / connector | Function | Connection / caveat |
|---|---|---|
| D3 / J2 signal | yaw | MG996R, external +5V/GND |
| D5 / J3 signal | shoulder | MG996R, external +5V/GND |
| D6 / J4 signal | elbow | MG996R, external +5V/GND |
| D9 / J5 signal | wrist pitch | MG90S, external +5V/GND |
| D10 / J6 signal | gripper | MG90S, external +5V/GND |
| D2 / J7 | cutoff auxiliary, input pullup | normally closed contact to GND; opening disables pulse generation |
| A0 / J8 | contact sensor | FSR high-side to logic 5V, 10k low-side to ground; 100nF A0-ground |
| D0 RX / D1 TX / J9 | 115200 baud 8N1 UART | Uno TX→Nano RX, Nano TX→Uno RX, common GND; 1k series each signal |
| 5V / GND / J10 | logic supply | regulated logic 5V; prevent USB backfeed with source selection / data-only USB |
| J1 | battery branch | keyed connector; fuse and cutoff in positive feed |
| J11 | servo distribution | rated terminals / soldered perfboard copper bus, never solderless board |

Timer1 generates servo pulses and is unavailable to other libraries/PWM uses. Timer0 maintains millis. D9/D10 are used as GPIO, not Arduino analogWrite. No Servo library install was required. D0/D1 conflict with USB serial and the Uno's normal console; physically select one host and reserve the pins only after inspecting actual MOR-X code. No MOR-X code/pin map was present in the provided workspace; no pins were silently reallocated.

## Current, cutoff and protection

Use a pessimistic screening jam allowance of 2.5A per standard servo and 0.8A per micro: 9.1A total. These are design assumptions for unknown clones, not measured current or manufacturer continuous values. The TowerPro MG996R source lists 1.4A stall; uncertainty justifies checking the supplied units. At 5V the pessimistic load is 45.5W; at 6.4V battery and 85% efficiency input is 8.36A plus logic. A 3A normal-current scenario dissipates ~2.65W in an 85%-efficient regulator. No thermal model has been measured.

Choose a DC cutoff rated ≥15A at ≥12V with a separate auxiliary contact, short wiring and strain relief. A 10A fuse is a provisional wire-protection selection; confirm trip curve, source fault current and connector ratings. It is not fast enough to guarantee servo protection. Optional 3A branch fuses for standard servos / 1A micro branches need measured inrush tests and cost allowance. A capacitor only bridges short transients: 2200uF at 5A gives 0.5V drop in 0.22ms; it cannot fix an undersized UBEC. Firmware has no motor-current sensor and cannot prove a jam is safe.

Cutoff must interrupt electrical power physically, independent of code. The auxiliary contact reports status; it is not the power switch. Loss of heartbeat issues a latched HOLD to avoid a sudden gravity drop; this still heats servos. Support the arm, release load, then use the physical cutoff. A transport strap/cradle is required for unattended stow. Battery low-voltage monitoring is an integration requirement, not implemented in this arm's firmware.

FSR is a contact detector, not a calibrated force transducer. A raw ADC threshold of 600 is a placeholder requiring no-load and contact calibration; shorted sensor reads as contact, broken sensor may never detect contact. Independent passive spring/slip protection must limit grip load even with sensor failure. Do not operate near people during initial trials.
