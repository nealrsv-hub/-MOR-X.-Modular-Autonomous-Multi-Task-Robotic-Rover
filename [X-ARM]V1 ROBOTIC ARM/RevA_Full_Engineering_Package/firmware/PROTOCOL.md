# MOR-ARM serial protocol, revision A

ASCII, 115200 baud, 8 data bits, no parity, 1 stop bit. One newline-terminated command per line; max 95 bytes excluding newline. CR accepted. Tokens separated by spaces/tabs. Numeric tokens must be finite and consume the entire token. No binary protocol, authentication, checksum, or automatic retry. Use a short wired link and a single host; corrupted but syntactically valid commands are possible. A production protocol should add sequence numbers/CRC.

Commands returning `OK MOVING` are acknowledged before motion finishes. Poll `STATUS` for `moving=0`; abort on any `ERR` or fault. New motion while busy is rejected. `STOP` always cancels the trajectory/teach replay and latches `STOPPED`; no automatic resume. On `CLEAR`, the next requested move starts from the last commanded estimate, not measured position.

| Command | Meaning |
|---|---|
| `PING` | Refresh 1000ms communication watchdog; reply `OK PONG` |
| `ROVER_STATIONARY 1` | Host assertion, refresh every 250ms; not an independent sensor measurement |
| `ROVER_STATIONARY 0` | Immediately latch stop; rover motion interlock |
| `CLEAR` | Clear fault only if recent heartbeat and stationary assertion |
| `ARM` | Enable PWM only if calibration build flag true, clear fault and interlocks satisfied |
| `HOME` | [0,75,-85,10,0] degrees, subject to full path screen |
| `STOW` | [0,110,-130,20,0] degrees, subject to full path screen |
| `MOVE_JOINT j angle ms` | j=0..4 integer; requested time 100..60000ms |
| `MOVE_TO x y z pitch ms` | Cartesian mm, tool pitch degrees; negative elbow branch, FK residual check |
| `GRIP_OPEN` / `PLACE` | Open at current pose; PLACE does not move to a drop point |
| `GRIP_CLOSE` / `PICK` | Close until contact or stroke end; PICK does not autonomously descend/lift |
| `TEACH_SAVE` | Save current commanded estimate in RAM, up to 8 points, idle/enabled only |
| `TEACH_CLEAR` | Clear RAM taught list |
| `REPEAT` | Nonblocking replay with checks before each segment |
| `STOP` | Hold current commanded estimate; remains electrically energized |
| `DISABLE` | Stop pulses; physical power not switched by firmware; arm can drop |
| `STATUS` | State, contact, latched fault, q_est and xyz_est; no encoder feedback |

Firmware ships with `CALIBRATION_VERIFIED=false`. It compiles but cannot ARM until a human completes physical calibration and deliberately changes that flag. Firmware initialization assumes the arm has been mechanically placed in HOME before first enable. There are no home switches, so an arbitrary physical start cannot be recovered safely in software. Servo pulse centers, directions and slopes in the sketch are provisional; use supplied horns and verify each axis with horn disconnected first.

Cubic interpolation is time-based and nonblocking; segment duration extends to cap commanded joint speed 20deg/s and acceleration 40deg/s². A 61-sample path screen rejects predicted floor breach or torque above 30% of specified stall under the assumed 50g payload and 1.3 factor. It is a screening approximation, not complete collision avoidance. The PC kinematics module does not apply firmware torque restriction by itself.

Errors: `ERR NUMBER`, `ERR RANGE`, `ERR IK`, `ERR COMMAND_OR_ARITY`, `ERR INTERLOCK`, `ERR BUSY_INTERLOCK_OR_PATH`, `ERR REPEATING`, `ERR TEACH`, `ERR REPEAT`, `ERR LINE_TOO_LONG`. Invalid commands do not refresh the heartbeat. Overflow discards through newline and latches RX_OVERFLOW. No dynamic Strings or delay-based motion loops are used. Status logging is short but UART writes can still briefly block; electrical cutoff is the independent stop layer. The AVR 250ms watchdog restarts locked on software hang; pulse stopping/reset may let the arm fall.

Teach mode is command-point recording, not hand-guided teaching: standard PWM servos expose no measured joint angles. The example pick/place file is a stored sequence scaffold, not a validated task program. Calibrated physical pick/place and force sensing remain NOT RUN.

Build (from MOR-ARM): `arduino-cli compile --fqbn arduino:avr:nano:cpu=atmega328 --build-path test_results/avr-build firmware/mor_arm`. No upload was performed. Native tests compile the exact same arm_core.h used by Arduino. The Python console defaults to offline operation; `--port` deliberately opens hardware and needs separate user authorization.
