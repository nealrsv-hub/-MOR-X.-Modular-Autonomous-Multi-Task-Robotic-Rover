# MOR-ARM evidence and prior-art register

Checked 16 November 2026. This is an engineering landscape search, not a patent clearance or novelty opinion. Prices and stock are snapshots, not quotations. No full arm CAD was copied.

| ID | Original / primary source | What it supports | MOR-ARM implication |
|---|---|---|---|
| R1 | [TheRobotStudio SO-ARM100 / SO-101](https://github.com/TheRobotStudio/SO-ARM100) | Printable articulated architecture; SO-101 wiring/assembly revisions | Learn cable-serviceability, not its complete geometry; smart-servo costs exceed this plan |
| R2 | [ROBOTIS OpenMANIPULATOR-X specifications](https://emanual.robotis.com/docs/en/platform/openmanipulator_x/specification/) | Four arm joints plus gripper, 380mm reach, 500g specified payload, bus servos | Same functional DOF is established; its load/repeatability are not transferable to PWM servos |
| R3 | [Elephant Robotics myCobot 280 Pi specifications](https://www.elephantrobotics.com/en/mycobot-280-pi-specifications-en/) | Six axes, 280mm radius, 250g nominal payload and 12V input | Compact modular joints useful; additional axes and electronics incompatible with cost target |
| R4 | [Yang et al., REPLAB, arXiv:1905.07447](https://arxiv.org/abs/1905.07447) | Reproducible low-cost learning platform and calibration/benchmarking | Use repeatable object sets and explicit calibration; not evidence for MOR-ARM load capacity |
| R5 | [Towards an objective evaluation of underactuated gripper designs, arXiv:1601.04547](https://arxiv.org/abs/1601.04547) | Underactuated compliant grippers must be compared on a common grasping task | Compare rigid pads and compliant pads on the same objects and offsets |
| R6 | [Tendon-driven gripper with passively switchable underactuated surface, arXiv:2008.05777](https://arxiv.org/abs/2008.05777) | Tendon, spring and passive adaptation mechanisms already exist | Tendon/spring adaptation itself is prior art, not our invention |
| R7 | [US8973958B2](https://patents.google.com/patent/US8973958B2/en) | Underactuated two-DOF finger encompassing/pinch mechanism | Compare actual claims before interpreting novelty or freedom to operate |
| R8 | [US6505870B1](https://patents.google.com/patent/US6505870B1/en) | Highly underactuated gripping actuation | Differential actuation has a long prior-art history |
| R9 | [TowerPro MG996R](https://towerpro.com.tw/product/mg996r/) | 55g, body 40.7 x 19.7 x 42.9mm; stall 9.4kgf cm at 4.8V and 11 at 6V; 4.8–6.6V | Use 4.8V torque conservatively on 5V rail; never call stall torque continuous. Seller clones need measurement |
| R10 | [TowerPro MG90S page](https://towerpro.com.tw/product/mg90s-3/) and [manufacturer-branded datasheet mirror](https://www.makerhero.com/img/files/download/Servo-mg90s-Datasheet.pdf) | Conflicting body/overall dimensions across versions: 22.5 x 12 x 35.5mm overall in drawing vs commonly listed 22.8 x 12.2 x 28.5mm envelope | ALL micro-servo CAD dimensions remain MEASURE-TO-CONFIRM. Use 1.8kgf cm at 4.8V for torque screening |
| R11 | [Hobbywing original 10A manual](https://support.hobbywingdirect.com/hc/article_attachments/20213639830803) | Original 2–6S variant supports 5V output and 10A | Specify exact original variant; similarly named V2/Car/HV variants can lack 5V or require 3S |
| R12 | [Hobbywing 8A manufacturer page](https://www.hobbywing.com/en/index.php/products/ubec-8a-2-3s100.html) | 2–3S product family exists | 8A nominal is below 9.1A pessimistic jam-current screen; cannot approve automatically |
| R13 | [Robu TowerPro catalog](https://robu.in/product-category/towerpro-servo-motor/) | Listing prices MG996R 180deg Rs409; normal-quality MG90S 180deg Rs126 | Exact stock, authenticity, rotation and invoice taxes require checkout verification |
| R14 | [RC Mumbai original UBEC](https://rcmumbai.com/products/hobbywing) | Rs2603, explicitly out of stock; 6–25.2V input, 5V option | Cannot form a purchasable budget BOM using this quote |
| R15 | [RC Hobby original UBEC](https://rchobby.in/product/hobbywing-ubec-10a-2-6s-in-india/) | Rs4200 and add-to-cart listing | Budget stress case, stock not independently reserved/confirmed |
| R16 | [RC Mumbai V2](https://rcmumbai.com/products/hobbywing-10a-ubec-v2) | Rs2393.43, out of stock, outputs 6/7.4/8.4V | Reject as direct 5V substitute |
| R17 | [MuJoCo source and inverse-dynamics notebook](https://github.com/google-deepmind/mujoco/blob/main/python/LQR.ipynb) | mj_inverse with qacc zero reports required generalized forces | Independent static torque check implemented in simulation |

Lacuna was available and actually queried. Its [REPLAB record](https://lacuna.tiptreesystems.com/work/replab-a-reproducible-low-cost-arm-benchmark-platform/version/art_8950d24728ae4ebba351363e477cba60) guided the calibration/benchmark direction; original paper R4 remains the evidence. The broad search also returned ROBEL, AirExo and MuSHR; none is evidence for a Rs5000 arm specification.

The retrieved Lacuna [Compliance Demand hypothesis](https://lacuna.tiptreesystems.com/hypothesis/compliance-demand-stratifying-soft-robot-policy-benchmarks-by-how-much-the-arm-ecabc185be7458d1) is a generated, unverified proposal about stratifying soft-arm benchmarks by required bending. MOR-ARM adaptation: stratify grasp tests by object offset/deformation requirement, with rigid-pad controls. This adaptation is our experimental hypothesis, not a published result and not a claim that this articulated arm is a continuum robot.

## Established, inferred, and unverified

- Established mechanisms: serial yaw/pitch arms, paired support cheeks, tendon transmission, series compliance, gravity counterbalance, captive-screw tool plates.
- Computed here: geometry, approximate torques, surrogate rail optimization, limited isotropic rail FEA, simplified dynamic trajectories, software test results.
- Unverified: actual servo continuous torque/current/accuracy; spring stiffness; pad friction; physical adaptation; FSR threshold/force mapping; purchased fits; fatigue; rover stability; manufactured performance and final cost.
- Research hypothesis: a replaceable compliance cartridge plus load-aware pose restriction could improve grasp survival at low cost without replacing all servos. Test 30 repetitions per object/offset, random order, fixed payload; report success, slip, peak current, deformation and failure rate. No claim of patentable novelty.

Further prior-art work must cover passive arm gravity balancing and removable spring cartridges, national patent families, claims and legal status. The two gripper patents are examples, not an exhaustive search or a legal conclusion.
