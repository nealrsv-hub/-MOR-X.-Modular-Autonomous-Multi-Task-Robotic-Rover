# X-ARM V1 verification plan

Record each test as **PASS / FAIL / NOT RUN**, with tool version, procedure, measurements and output files. Do not substitute estimates for observed hardware tests.

| Test | Acceptance basis | Current status |
|---|---|---|
| CAD topology and interference | Solids valid; no unintended part collisions | NOT RUN |
| Maximum reach/joint envelope | Matches measured model and mechanical limits | NOT RUN |
| Joint load and deflection | Documented assumptions, margin and method | NOT RUN |
| Kinematics | Forward/inverse consistency and unreachable targets | NOT RUN |
| Firmware build | Repeatable successful build logs | NOT RUN |
| Parser / limits / timeout | Automated test evidence | NOT RUN |
| Simulation stow/deploy | Reproducible model and results | NOT RUN |
| Mechanical mounting stability | Rover physical geometry measured | NOT RUN |
| Payload pickup (50 g target) | Safe real-world repeated test | NOT RUN |
| Servo current and thermal check | Measured using suitable instruments | NOT RUN |

Store raw evidence in `../test_results/` and identify test environment. Confirm safety before powering any hardware.
