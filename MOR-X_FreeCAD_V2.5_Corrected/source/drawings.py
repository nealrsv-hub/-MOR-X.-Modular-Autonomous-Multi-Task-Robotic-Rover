"""Generate review drawings from FreeCAD TechDraw projections and CAD hole centers."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'drawings'
INK, ORANGE, MUTED = '#172c3b', '#b54618', '#526b7a'
VIEWS = [('TOP', (0, 0, 1), [.065, .442, .545, .410]),
         ('RIGHT SIDE', (0, -1, 0), [.065, .193, .545, .214]),
         ('FRONT', (1, 0, 0), [.624, .193, .319, .214])]

# Machining features with draft geometry are dimensioned for design review.
SHEETS = [
    ('101', 'LowerDeck', 'Battery skid deck', 'Aluminium sheet', 'Break edges. M3 tray holes and M5 tie holes are on the same plate.'),
    ('102', 'SkidTieL', 'Skid attachment strap', 'Aluminium flat stock', 'Quantity 2. 1 mm relief at the outer end, reflected installation as shown in native model.'),
    ('103', 'ElectronicsDeck', 'Raised electronics deck', 'Aluminium sheet', 'Rail centers ±130 from Y datum in master. Ø16 cutoff opening is provisional.'),
    ('104', 'MotorBracketFrontLeft', '90° motor mounting bracket', 'Aluminium, bent or machined', 'Quantity 4. The depicted bend is a formed envelope. Confirm purchase pattern and bend radius before a flat pattern.'),
    ('105', 'ArmBridge', 'X-ARM reinforcement bridge', 'Aluminium plate', 'Arm M4 pattern shifted +2 mm forward; both underside rows have 5 mm to neighboring 2020 crossmembers.'),
    ('106', 'FootPlateL', 'Front stabilizer plate', 'Aluminium plate', 'Quantity 2. Verify M8 sleeve retention and screw engagement before load tests.'),
    ('107', 'CutoffPlate', 'Actuator cutoff mounting plate', 'Aluminium sheet', 'Ø16 is a design allocation. Confirm body, terminal exit and rated hardware.'),
    ('108', 'ElectronicsGuard', 'Electronics side guards', 'PETG', '8 new 23 × 4 mm side vents; retain four 20 × 13 mm wire windows. Check printed-wall stiffness.'),
    ('109', 'ElectronicsCover', 'Removable vented cover', 'PETG', '16 slots 4 × 24 mm. Clip or threaded retention and print-bed size to be confirmed.'),
    ('110', 'BatteryTray', 'LiPo restraint tray', 'PETG', 'Four strap apertures, 16 × 3 mm. Radius edges and verify the pack before printing.'),
    ('111', 'Cradle', 'Removable rear storage tray', 'PETG', 'Four 18 × 4 strap openings. Drone footprint and restraint-load measurements required.'),
    ('116', 'XA_ShoulderCheekL', 'Left shoulder cheek Rev B', 'PETG', '4 mm panel, two servo slots preserved. Servo window 43 × 21. Print broad face down; qualify ear/clamp strength.'),
    ('117', 'XA_BasePlate', 'X-ARM base plate Rev B', 'PETG', 'New holes use M3 flat-head screws from underside. Countersink proof and thread engagement pending.'),
    ('118', 'XA_YawStop1', 'Positive yaw stop Rev B', 'Aluminium', '2× M3×0.5 blind upward from base; 5 mm minimum effective thread. Tip 5 mm wide; top at local Z57.'),
    ('119', 'XA_YawStopM1', 'Negative yaw stop Rev B', 'Aluminium', 'Mirrored installation about Y=0. Same blank as 118 rotated 180° about Z. Tap upward from base.'),
]


def fmt(mm):
    return f'{mm:.2f}'.rstrip('0').rstrip('.')


def screen_point(v, orientation):
    if orientation == 'TOP':
        return (v.x, v.y)
    if orientation == 'RIGHT SIDE':
        return (v.x, v.z)
    return (-v.y, v.z)


def project(shape, orientation, direction):
    output = TechDraw.projectEx(shape, V(*direction))
    lines = []
    for index in (0, 1, 2, 3):
        for edge in output[index].Edges:
            array = [screen_point(p, 'TOP') for p in edge.discretize(Deflection=.09)]
            if orientation != 'TOP':
                array = [(y, -x) if orientation == 'RIGHT SIDE' else (y, x) for x, y in array]
            if len(array) >= 2:
                lines.append(array)
    return lines


def setup_projection(axis, lines, orientation):
    points = []
    for array in lines:
        xx, yy = zip(*array)
        axis.plot(xx, yy, color=INK, lw=.85, solid_capstyle='round')
        points.extend(array)
    axis.set_aspect('equal', adjustable='box')
    axis.axis('off')
    x, y = zip(*points)
    x0, x1, y0, y1 = min(x), max(x), min(y), max(y)
    offset = max(x1 - x0, y1 - y0) * .10 + 2
    axis.set_xlim(x0 - 1.8 * offset, x1 + .7 * offset)
    axis.set_ylim(y0 - 1.8 * offset, y1 + .52 * offset)
    axis.set_title(orientation, fontsize=9, fontweight='bold', loc='left', color=INK, pad=4)
    dimensions(axis, x0, x1, y0, y1, offset)
    return x0, y0


def dimensions(axis, x0, x1, y0, y1, gap):
    at_y = y0 - .85 * gap
    at_x = x0 - .82 * gap
    for x in (x0, x1):
        axis.plot([x, x], [y0 - .15 * gap, at_y - .14 * gap], color=ORANGE, lw=.55)
    for y in (y0, y1):
        axis.plot([x0 - .15 * gap, at_x - .14 * gap], [y, y], color=ORANGE, lw=.55)
    axis.annotate('', (x0, at_y), (x1, at_y), arrowprops={'arrowstyle': '<->', 'color': ORANGE, 'lw': .7, 'shrinkA': 0, 'shrinkB': 0})
    axis.text((x0 + x1) / 2, at_y - .35 * gap, fmt(x1 - x0), fontsize=8, color=ORANGE, ha='center', va='top')
    axis.annotate('', (at_x, y0), (at_x, y1), arrowprops={'arrowstyle': '<->', 'color': ORANGE, 'lw': .7, 'shrinkA': 0, 'shrinkB': 0})
    axis.text(at_x - .25 * gap, (y0 + y1) / 2, fmt(y1 - y0), fontsize=8, color=ORANGE, ha='right', va='center', rotation=90)


def holes(shape, orientation, x0, y0):
    expected = {'TOP': V(0, 0, 1), 'RIGHT SIDE': V(0, 1, 0), 'FRONT': V(1, 0, 0)}[orientation]
    bores = set()
    for face in shape.Faces:
        surface = face.Surface
        if not isinstance(surface, Part.Cylinder) or face.Orientation != 'Reversed':
            continue
        if abs(expected.dot(surface.Axis)) < .99:
            continue
        midpoint = screen_point(surface.Center, orientation)
        bores.add(tuple(round(v, 3) for v in (midpoint[0] - x0, midpoint[1] - y0, 2 * surface.Radius)))
    return sorted(bores)


def sheet(data):
    title, stock, instruction = (data[k] for k in ('title', 'stock', 'instruction'))
    figure = plt.figure(figsize=(11.69, 8.27), facecolor='white')
    figure.text(.055, .937, f'MOR-X / V2.5 / {title}', fontsize=23, fontweight='bold', color=INK)
    figure.text(.057, .901, f'{stock}     •     Dimensions in mm     •     Third-angle views', color=MUTED, fontsize=9)
    figure.add_artist(plt.Line2D([.055, .945], [.881, .881], color=INK, lw=1.1))
    results = []
    for view, _, rect in VIEWS:
        axis = figure.add_axes(rect)
        x0, y0 = setup_projection(axis, data['views'][view]['lines'], view)
        bores = data['views'][view]['bores']
        if bores:
            results.append((view, bores))
            for x, y, _ in bores:
                axis.plot(x0 + x, y0 + y, marker='+', color=ORANGE, mew=.65, ms=4)

    # Bore coordinates use the projected lower-left part edge as local origin.
    figure.text(.632, .82, 'Hole and bore coordinates', fontsize=11, fontweight='bold', color=INK)
    line = .793
    if not results:
        figure.text(.632, line, 'Rectangular features shown in the CAD views.', fontsize=8, color=MUTED)
    for view, bores in results:
        figure.text(.632, line, f'{view}     (horizontal, vertical, Ø)', fontsize=7.3, fontweight='bold', color=MUTED)
        line -= .021
        for i in range(0, len(bores), 2):
            value = '      '.join(' / '.join(fmt(x) for x in row) for row in bores[i:i + 2])
            figure.text(.632, line, value, fontsize=7.4, family='monospace', color=INK)
            line -= .018
        line -= .009
    figure.add_artist(plt.Line2D([.055, .945], [.175, .175], color=INK, lw=.65))
    figure.text(.057, .144, data['dimensions'], fontsize=9, color=INK)
    figure.text(.057, .119, instruction, fontsize=8.1, color=MUTED)
    figure.text(.057, .087, 'PROTOTYPE REVIEW ONLY     •     DO NOT SCALE     •     Material grades and fits to be confirmed', fontsize=8.3, fontweight='bold', color=ORANGE)
    return figure


def export_projections():
    global App, Part, V, TechDraw
    import FreeCAD as App
    import Part
    from FreeCAD import Vector as V
    sys.path.insert(0, str(Path(App.getHomePath()) / 'lib'))
    import TechDraw
    OUT.mkdir(exist_ok=True)
    doc = App.openDocument(str(ROOT / 'freecad/MOR-X_V2.5_MASTER.FCStd'))
    documents = [(doc, line) for line in SHEETS]
    for s, side in enumerate(('Left', 'Right')):
        wearable = App.openDocument(str(ROOT / f'freecad/wearable_controllers/{side}_Controller.FCStd'))
        documents.extend([(wearable, (str(112 + 2 * s), 'PodBase', f'{side} hand shell and strap guides', 'PETG', 'Generic fit envelope. Confirm strap, USB module alignment and battery insulation.')),
                          (wearable, (str(113 + 2 * s), 'PodLid', f'{side} hand control faceplate', 'PETG', 'Verify control motion, reach, retention and exact panel dimensions before printing.'))])
    sheets = []
    for document, (number, key, title, stock, instruction) in documents:
        part = document.getObject(key)
        shape = part.Shape.copy()
        views = {}
        for view, direction, _ in VIEWS:
            lines = project(shape, view, direction)
            x, y = zip(*(point for line in lines for point in line))
            views[view] = {'lines': lines, 'bores': holes(shape, view, min(x), min(y))}
        sheets.append({'number': number, 'key': key, 'title': f'{number}  {title}', 'stock': stock,
                       'instruction': instruction, 'dimensions': part.DrawingDimensions, 'views': views})
    (OUT / 'FreeCAD_projections.json').write_text(json.dumps(sheets), encoding='utf-8')
    for document in {d.Name: d for d, _ in documents}.values():
        App.closeDocument(document.Name)


def compose():
    global plt
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    sheets = json.loads((OUT / 'FreeCAD_projections.json').read_text(encoding='utf-8'))
    with PdfPages(OUT / 'MOR-X_Drawing_Pack.pdf', metadata={'Title': 'MOR-X V2.5 dimensioned review drawings'}) as pdf:
        for data in sorted(sheets, key=lambda row: row['number']):
            fig = sheet(data)
            pdf.savefig(fig)
            fig.savefig(OUT / f'MX24-{data["number"]}_{data["key"]}.svg')
            plt.close(fig)


if __name__ == '__main__':
    if '--compose' in sys.argv:
        compose()
    else:
        export_projections()
