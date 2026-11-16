# Source-file migration tracker

The connected engineering laptop was unavailable during initial repository setup. This file is a **tracker, not proof that the listed artifacts exist or were uploaded**.

| Referenced or expected artifact | Destination | State |
|---|---|---|
| `L1ARM.V1.FCStd` (referenced native CAD file) | `cad/` | Not imported — location and contents unverified |
| `MOR_ARM_RevA.FCStd` (referenced native CAD file) | `cad/` | Not imported — location and contents unverified |
| Other native CAD assemblies | `cad/` | Pending discovery |
| STEP/STL exports | `step/`, `stl/` | Pending discovery |
| Engineering drawings | `drawings/` | Pending discovery |
| Existing controller firmware | `firmware/` | Pending discovery |
| Host controller/kinematics source | `control/` | Pending discovery |
| Simulation assets and parameters | `simulations/` | Pending discovery |
| Actual build/test logs | `test_results/` | Pending discovery |
| BOMs, calculations and reports | `bom/`, `mechanical/`, `reports/` | Pending discovery |

## Import checklist

1. Locate real files in the authorized MOR-ARM engineering workspace.
2. Record each file's original path, size, purpose, version and relevant license.
3. Scan content and metadata for API keys, passwords, emails, phone numbers, student IDs, addresses, private device names, network credentials, and confidential third-party material. Redact before import.
4. Confirm that CAD exports are valid and source documents contain no unreviewed private information.
5. Upload actual files; do not replace unavailable binaries with invented placeholders.
6. Mark imported assets in this tracker and link to their exact commit.
