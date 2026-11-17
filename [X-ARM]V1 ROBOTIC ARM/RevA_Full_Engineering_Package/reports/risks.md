# Risk register and release gates

| Risk | Consequence | Present mitigation | Remaining evidence / gate |
|---|---|---|---|
| Shoulder sustained torque insufficient | overheating, collapse, gear damage | failed horizontal screen retained; pose restriction; locked firmware | measure usable continuous torque/duty or redesign drive; 50g full reach NOT accepted |
| Unknown servo holes/spline/rotation | poor fit, travel collision | explicit unverified dimensions; supplied horns | actual purchased servo measurements and fit coupons |
| FDM anisotropy and creep | bracket/rail fracture | perimeter-oriented rails, replaceable parts, conservative material screen | coupon tests; load test; creep/fatigue and bolted assembly FEA |
| Spring break / over-center | snap-back, unexpected motion | optional, zero capacity credit | guarded spring test; anchor proof load and retaining tether |
| Tendon slip, stretch or jam | dropped object, unequal force | independent compliant paths and contact detection proposal | routing/return spring trials; pad-offset grasp benchmark |
| FSR error or coil bind | crushing / servo stall | firmware contact stop plus independent cutoff | threshold calibration and actual mechanical overload limiter; spring alone is NOT a force cap |
| Power brownout or incorrect UBEC variant | resets, motor/logic damage | dedicated 5V bus, separate logic, exact variant requirement | load/voltage/current/thermal tests and quote for correct stock |
| Link loss or software hang | unsupported falling arm or hot hold | latched hold, AVR watchdog, physical cutoff | oscilloscope timing; supported real-arm loss tests; manual cradle |
| Rover tip or motion | collision/drop | fresh stationary assertions; base envelope | actual mass/CG/support polygon and full chassis collision tests |
| Budget exceeded | incomplete build / unsafe substitutions | honest itemized BOM; no orders | source safe components under cap or user changes requirements |
| Uncertified trajectory clearance | collision between sampled poses | 21 actual BRep samples on home/stow path; limits | continuous sweep / dense tests including screws/cables and actual geometry |
| Unverified production details | non-assemblable printed parts | editable generator and interface register | pitch hard stops, spline/horn adapters, retention, fastener-length/access audit |

No person-safe collaborative rating, medical use, heavy lifting or autonomous driving/manipulation is claimed. Physical actuator cutoff and mechanical support are required during testing. The unit is not build-released or electrically commissioned.
