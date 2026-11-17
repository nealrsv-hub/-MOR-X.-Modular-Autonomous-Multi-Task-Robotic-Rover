# Mass, centre of gravity and static stability

| Configuration | Mass kg | CG X / Y / Z mm | Wheel-only nearest edge mm | Front edge mm | Left edge mm | With front feet mm |
|---|---:|---|---:|---:|---:|---:|
| Original home | 4.342 | 24.50 / −0.61 / 86.44 | 102.50 | 102.50 | 172.11 | — |
| Stow | 4.342 | 22.25 / −0.61 / 86.13 | 104.75 | 104.75 | 172.11 | — |
| Forward, 50 g | 4.392 | 30.68 / −0.61 / 83.67 | 96.32 | 96.32 | 172.11 | 138.32 |
| Lateral, 50 g | 4.392 | 25.63 / 7.68 / 83.67 | 101.37 | 101.37 | 163.82 | 143.37 |

FreeCAD computes each solid centre of mass. The script weights that position by the model mass and adds a 50 g payload at the nominal tool point in the extension cases. Densities are 2.70 g/cm³ for aluminium, 1.27 g/cm³ for solid PETG and 7.85 g/cm³ for steel. Selected purchase estimates are 180 g per wheel, 100 g per encoder motor, 185 g for the 3S battery and 16 g per dual driver. The modeled aluminium profile is approximately 0.661 kg/m. Replace these values with scale readings. Fasteners, loose harness weight, real payload restraints, arm BEC and the unidentified drone are excluded from the estimate. Bases, arm hardware, electronics and cradle models contribute where listed in the CAD tree.

The ground polygon assumes all four wheel centers carry load on a flat surface. Its stations are X=±127 and Y=±171.5 mm. With a valid ground contact, the screw feet add a support edge at X=169 with feet at Y=±104 mm. Foot-assisted figures assume the feet have preload and no flex. The displayed forward and lateral CAD poses use the corresponding lowered feet, and the wheel-only case retains the same masses and coordinates for comparison. Wheel-only first-tip angles in the rigid, level-load model are 49.02–50.57°. Rough floors, acceleration, compliance, wheel unloading and uncertain sensor/payload positions may reduce margins. The model presents static geometry, including the known unavailable lateral approach.

For a bench mass update, weigh the wheeled chassis, arm, electronics, pack and cradle separately. Measure X and Y CG by wheel scales with an empty and a weighted tool. Add the actual drone as a known mass and support location before using the cradle. Check front supports with the selected floor pads and preload.

[Mass-property source results](validation.json) · [Chassis option results](chassis_trade_study.csv)
