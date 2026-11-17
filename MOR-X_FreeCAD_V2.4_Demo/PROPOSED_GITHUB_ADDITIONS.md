# Proposed additions to the private MOR-X repository

Repository `nealrsv-hub/-MOR-X.-Modular-Autonomous-Multi-Task-Robotic-Rover`. Proposed new prefix `MOR-X_FreeCAD_V2.4_Demo/`.

| Folder under proposed prefix | Additions |
|---|---|
| Root | `README.md`, `PROPOSED_GITHUB_ADDITIONS.md` |
| `source/` | `parameters.json`, `build_morx.py`, `validation.py`, `arm_sweep.py`, `render_views.FCMacro`, `drawings.py`, `compose_demo.py`, `chassis_trade_study.py` |
| `freecad/` | Master, six standalone rover modules, three arm pose files and two controller files |
| `exports/` | Full assembly and eight module/controller STEP files. Eight printable concept STLs |
| `drawings/` | PDF, 15 SVG drawing sheets and `FreeCAD_projections.json` |
| `renders/` | `VIEW_INDEX.md`, 20 saved CAD views, overview PNG and assembly GIF |
| `exploded/` | Native assembly, exploded image and step-by-step notes |
| `analysis/` | Verification and collision JSONs, trade study CSV and the engineering reports |
| `bom/` | `MOR-X_BOM.csv`, `fabrication_cut_list.csv` |

The proposal omits transient files, individual animation frames, raw manufacturer downloads in `source/vendor/` and the GUI log. The readme links to the supplier downloads. The native assembly and engineering STEP export contain the integrated supplier and Rev A geometry, so the review should cover both before adding the new folder. Source regeneration uses the original repository arm model already present in its existing path. Local staging is ready for review. Repository changes require explicit authorization.
