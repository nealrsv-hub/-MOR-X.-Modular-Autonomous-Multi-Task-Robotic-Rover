# Complete-arm architecture selection

Function chain: rover attachment → supported yaw → shoulder pitch → removable upper link → elbow pitch → forearm → wrist pitch → powered compliant gripper. Critical contradictions: distal motors add torque; reductions reduce speed/travel; flexible fingers tolerate offset but reduce placement precision; cheap supplies undermine electrical margin.

| Feature | A: direct servo / paired rails | B: proximal elbow motor / parallelogram | C: base tendon / elastic backbone |
|---|---|---|---|
| Four arm axes | yaw + independent 3 pitch servos | yaw, shoulder and base-side elbow drive with 4-bar; wrist pitch | yaw and 3 pitch capstans with antagonistic cables |
| Fifth actuator | wrist-mounted spool with series compliant jaw tendons | remotely actuated spring fingers | base gripper tendon with differential |
| Structure | two flat printed rails per link, outer supports | paired 4-bar links, extra pivots, moving tool plate | split composite/FDM links, pulley towers, adjustable tension |
| Gravity reduction | optional shoulder spring; no credited assistance | shift 55g elbow motor to shoulder | move most motors to base; elastic assistance |
| Stow | joint fold, removable transport cradle/strap | 4-bar fold constrained by link loop | fold limited by cable bend and tension |
| Estimated total mass | ~0.55–0.65kg incl electronics; CAD-informed | 0.60–0.75kg estimate | 0.55–0.75kg estimate |
| Reach target | 225mm | 225mm | 225mm |
| 50g horizontal shoulder screening | 0.469Nm with final mass allowances | ~0.36Nm early estimate before final linkage mass | ~0.25–0.33Nm early estimate, friction and pretension unknown |
| Estimated hardware cost | see BOM, cap NOT met with verified 10A listing | A plus Rs450–800 | A plus Rs700–1400 |
| Main risk | servo torque, unknown fit; pose restrictions needed | linkage play, coupling, more bearings | cable creep/hysteresis, coupling, tuning |
| Build complexity | medium prototype; final fits still required | high for budget | high, research prototype |
| Reliability | few transmission parts, exposed wires need restraint | many wearing pivots | tension and routing sensitive |
| Upgrades | change links, servo mount cartridges, add encoders | replace rods/bearings and drive ratios | encoders/tension sensing needed |

B and C are engineering estimates, not simulated performance claims. Removing a 55g motor from 95mm radius alone reduces shoulder gravity torque by 0.0512Nm; it does not account for added rods/pulleys. All candidates retain five actuators; no continuous-rotation servo substitutions.

## Quantitative decision matrix

Scores 1–5, higher better; engineering judgment, not measurements. Cost score is relative, not evidence that any current quoted BOM meets Rs5000.

| Criterion | Weight | A | B | C |
|---|---:|---:|---:|---:|
| Cost | 0.20 | 4 | 2 | 1 |
| Manufacturability | 0.15 | 5 | 3 | 2 |
| Reliability/calibration | 0.15 | 4 | 3 | 2 |
| Torque / moving mass | 0.20 | 2 | 4 | 5 |
| Fold / stability | 0.10 | 4 | 3 | 3 |
| Maintainability / upgrades | 0.10 | 5 | 4 | 3 |
| Differentiation | 0.10 | 3 | 4 | 5 |
| Weighted score | 1.00 | **3.75** | **3.20** | **2.90** |

Select A for this first executable engineering package. This is conditional selection, not manufacture release. If full extension carrying 50g is mandatory, A's shoulder screen FAILS; select a measured stronger shoulder drive or develop B/C and rerun cost/torque/fit checks. Switching the weight toward torque/novelty can favor C; therefore the result is preference-dependent.

TRIZ separation: keep most stiffness in rail perimeter, remove low-contribution inner material; separate sacrificial soft pads from replaceable rigid fingers. Functional analogy: tendon and spring compliance dissipates mismatch after first contact; this is not evidence of biological equivalence. Unconventional research path C combines cable-driven manipulation with passive elastic energy storage and task-stratified control; requires bench hysteresis mapping and tension-loss tests.
