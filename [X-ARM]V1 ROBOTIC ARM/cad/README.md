# FreeCAD — X-ARM V1 main assembly

## Files
- [`L1ARM.V1.FCStd`](L1ARM.V1.FCStd) — **original main FreeCAD Rev A assembly**, copied without modification from the laptop's MOR-X engineering folder.
- [`build_freecad.py`](build_freecad.py) — FreeCAD Python generator; use with [`../mechanical/parameters.json`](../mechanical/parameters.json).

### File integrity
- SHA-256: `64f6ba7ed06b5091da9f7335c638d1e900b98f8e4eac4e77001b4f16ee837e50`
- Size: 123,405 bytes
- Same binary as local `MOR_ARM_RevA.FCStd`; redundant filename not uploaded.
- Contains real saved FreeCAD objects and geometric shapes. It is **not** merely a placeholder.

### Engineering caution
- This is a **digital design for review only**, not certified for manufacture or powered testing.
- The native file includes named generated BRep solids rather than a fully constrained assembly. Edit source parameters and regenerate, then rerun CAD and engineering validation.
- Full-horizontal-reach 50 g shoulder torque screening fails; cost estimate is above target. Physical validation pending.
- Preserve source version and maintain repository confidentiality pending patent review.
