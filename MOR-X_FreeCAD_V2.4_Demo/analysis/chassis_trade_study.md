# Chassis options and arm bridge screening

The frame geometry, four wheel stations and 29 mm nominal clearance are shared. The study varies bridge thickness and uses the existing assembly’s forward-extension mass and CG. The structural proxy treats the bridge as a simply supported aluminium beam with a 90 mm span, 96 mm effective width, 69 GPa elastic modulus and a 60 N center load. A 0.035 mm deflection limit is a screening assumption. Plate deflection follows `δ = F × L³ / (48 × E × I)`, with `I = b × t³ / 12`. The complete bridge is represented by its CAD net area for mass. The result omits local base moment, joint compliance, extrusion bending and the stabilizers’ uneven contact loads.

| Configuration | Bridge | Mass with 50 g | Stock cost Δ estimate | Relative bending stiffness | Deflection proxy | Front margin | Fabrication and assembly |
|---|---:|---:|---:|---:|---:|---:|---|
| Compact | 3 mm | 4.241 kg | −₹83 | 0.216 | 0.061 mm, FAIL | 99.1 mm | Same joints, thin stock. Less stiffness reserve. |
| Built demo | 5 mm | 4.392 kg | ₹0 | 1.000 | 0.013 mm, PASS | 96.3 mm | Commercial plate, two cutouts and drilled bolt patterns. |
| Reinforced | 6 mm | 4.467 kg | +₹41 | 1.728 | 0.008 mm, PASS | 95.0 mm | Same process with thicker stock and longer fasteners. |
| Lighter lid and bridge | 4 mm | 4.300 kg | −₹58 | 0.512 | 0.026 mm, PASS | 97.6 mm | Requires redesigned lid with proof of protection and cooling. |

OpenMDAO SLSQP minimized estimated mass over 3–6 mm with the deflection and common packaging constraints above. It converged at 3.613 mm in the idealized model. Sensitivity follows the cubic thickness term: changing the effective span by ±10 mm changes predicted deflection by roughly −30%/+37%. The selected 5 mm plate preserves geometric stiffness reserve while loading and joint capacity are unresolved. Cost deltas use scenario inputs ₹550/kg aluminium and ₹1,000/kg PETG, before scrap, process and supplier quotes. No extra extrusion is required for any row.

The load path runs from the arm base through the four M4 locations into the bridge, through the two front 2020 crossmembers into the longitudinal rails, and into the wheels or preloaded front pads. At the bench, use the measured stock profile and bolt stack to check crossmember twist and local deflection at the base, then load the bridge with a static surrogate. Detailed FEA and topology optimization are deferred pending the actual extrusion section, support stiffness and arm joint loads. The arm torque and yaw failures are independent of increasing bridge thickness.

[OpenMDAO values](chassis_trade_study.csv) · [Reproducible screen](../source/chassis_trade_study.py)
