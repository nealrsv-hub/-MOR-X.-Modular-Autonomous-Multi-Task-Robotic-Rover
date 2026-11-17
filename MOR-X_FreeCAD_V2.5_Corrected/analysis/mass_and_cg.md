# Rover mass, centre of gravity and stability

| Pose | Mass kg | CG X / Y / Z mm | Wheel-only nearest edge mm | With deployed feet mm |
|---|---:|---|---:|---:|
| Home | 4.365 | 25.26 / −0.62 / 86.60 | 101.74 | — |
| Stow | 4.365 | 23.02 / −0.62 / 86.30 | 103.98 | — |
| Forward extension, 50 g scenario | 4.415 | 31.42 / −0.61 / 83.85 | 95.58 | 137.58 |
| Lateral extension, 50 g scenario | 4.415 | 26.41 / +7.64 / 83.85 | 100.59 | 142.59 |

Mass estimates use FreeCAD solid centroids, 2.70 g/cm³ aluminium, 1.27 g/cm³ solid PETG and 7.85 g/cm³ steel. Envelopes retain the original purchased-mass assumptions. The two stops and cheek account for most of the 23.6 g increase from V2.4, with a small reduction from the countersinks and side vents. Fasteners, cable sets, drone, regulator selection and the raised-pin spring study are omitted. A 50 g mass at the nominal tool point supplies a stress and stability case. Shoulder reach qualification is assessed separately.

The flat-ground wheel support polygon is X ±127 mm and Y ±171.5 mm. The optional foot pads yield an expanded front edge at X169 and Y ±104 when both are preloaded against a flat floor. The closest static margin under the tested payload scenario is 95.58 mm in front extension. Actual margin depends on real weight, tyre contact, acceleration, floor and whether the feet share load. No dynamic tipping, wheel unloading or impact certification is inferred from this calculation.

[FreeCAD mass-property outputs](validation.json) · [Direction-specific drive load screen](motor_driver.md)
