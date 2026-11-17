"""Compose presentation images and GIF from the saved native FreeCAD views."""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'renders'
WHITE, INK, MUTED, ACCENT = (252, 252, 252), '#183341', '#566d78', '#be4d22'


def font(size, bold=False):
    return ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf', size)


def read(path):
    with Image.open(path) as source:
        image = source.convert('RGB')
    diff = ImageChops.difference(image, Image.new('RGB', image.size, image.getpixel((0, 0))))
    box = diff.convert('L').point(lambda v: 255 if v > 14 else 0).getbbox()
    if not box or (box[2] - box[0]) * (box[3] - box[1]) < image.width * image.height * .015:
        raise ValueError(f'Native view appears empty: {path.name}')
    return image, box


def paste_preview(canvas, path, position, size):
    im, bounds = read(path)
    x0, y0, x1, y1 = bounds
    cropped = im.crop((max(0, x0 - 16), max(0, y0 - 16), min(im.width, x1 + 16), min(im.height, y1 + 16)))
    scaled = ImageOps.contain(cropped, size, Image.Resampling.LANCZOS)
    canvas.paste(scaled, (position[0] + (size[0] - scaled.width) // 2, position[1] + (size[1] - scaled.height) // 2))


def overview():
    board = Image.new('RGB', (1700, 1050), WHITE)
    draw = ImageDraw.Draw(board)
    draw.rectangle((0, 0, 1700, 18), fill=INK)
    draw.text((68, 53), 'MOR-X V2.5', font=font(56, True), fill=INK)
    draw.text((70, 128), 'Modular mecanum rover  /  FreeCAD engineering prototype', font=font(24), fill=MUTED)
    draw.line((68, 177, 1628, 177), fill=INK, width=2)
    paste_preview(board, R / '01_isometric.png', (53, 191), (1050, 715))
    draw.line((1115, 203, 1115, 911), fill='#c4cdd1', width=2)
    paste_preview(board, ROOT / 'exploded/01_exploded.png', (1145, 235), (447, 309))
    draw.text((1148, 206), 'Exploded assembly', font=font(27, True), fill=INK)
    draw.text((1148, 570), '360 × 280 mm', font=font(35, True), fill=INK)
    draw.text((1149, 619), '2020 frame, 388 mm across wheels', font=font(20), fill=MUTED)
    draw.text((1148, 668), '29 mm', font=font(35, True), fill=INK)
    draw.text((1149, 716), 'Nominal clearance, stabilizers parked', font=font(20), fill=MUTED)
    draw.text((1148, 772), 'X-ARM Rev B', font=font(31, True), fill=INK)
    draw.text((1149, 818), 'Revised cheek and anchored stops.', font=font(20), fill=ACCENT)
    draw.line((68, 928, 1628, 928), fill=INK, width=2)
    draw.text((70, 951), 'Transparent volume marks the rear FPV storage allocation.', font=font(21), fill=MUTED)
    draw.text((1170, 951), 'PROTOTYPE ENGINEERING DEMO', font=font(20, True), fill=ACCENT)
    board.save(R / 'MOR-X_Review_Overview.png')


def animation():
    files = sorted((R / 'animation_frames').glob('frame_*.png'))
    if len(files) != 61:
        raise RuntimeError(f'Need 61 saved CAD frames, received {len(files)}.')
    stages = ('Frame and battery skid', 'Four independent drives', 'Control and power deck',
              'Arm reinforcement and stabilizers', 'Rev B X-ARM and rear storage', 'Assembled MOR-X V2.5')
    frames = []
    for i, path in enumerate(files):
        im, _ = read(path)
        frame = Image.new('RGB', (im.width, im.height + 82), WHITE)
        frame.paste(im, (0, 58))
        draw = ImageDraw.Draw(frame)
        draw.rectangle((0, 0, frame.width, 8), fill=INK)
        draw.text((30, 21), 'MOR-X V2.5 / MODULAR ASSEMBLY', font=font(22, True), fill=INK)
        draw.text((30, frame.height - 37), stages[min(i // 10, 5)], font=font(21, True), fill=ACCENT)
        frames.append(frame.quantize(colors=144))
    timing = [110] * len(frames)
    timing[0], timing[-1] = 800, 1300
    frames[0].save(R / 'MOR-X_Assembly.gif', save_all=True, append_images=frames[1:], duration=timing, loop=0, optimize=False)


def stop_comparison():
    board = Image.new('RGB', (1560, 1080), WHITE)
    draw = ImageDraw.Draw(board)
    draw.rectangle((0, 0, 1560, 12), fill=INK)
    draw.text((64, 40), 'X-ARM yaw stop and shoulder cheek', fill=INK, font=font(42, True))
    draw.text((65, 100), 'MOR-X V2.5  /  Geometry from FreeCAD', fill=MUTED, font=font(22))
    draw.line((65, 149, 1495, 149), fill=INK, width=2)
    paste_preview(board, R / '16_yaw_stop_before_after.png', (122, 232), (1316, 685))
    draw.text((118, 173), 'REV A', fill=ACCENT, font=font(23, True))
    draw.text((118, 206), 'Original floating stop and split cheek', fill=MUTED, font=font(19))
    draw.text((906, 173), 'REV B', fill=ACCENT, font=font(23, True))
    draw.text((906, 206), 'Anchored low stop and connected cheek', fill=MUTED, font=font(19))
    draw.line((65, 938, 1495, 938), fill=INK, width=2)
    draw.text((65, 962), '3 known collisions reproduced in Rev A', fill=MUTED, font=font(21))
    draw.text((825, 962), '0 unintended overlaps in 567 Rev B CAD samples', fill=INK, font=font(21,True))
    draw.text((65, 1011), 'Stop and cheek shown with the base at zero yaw. Prototype geometry review.', fill=MUTED, font=font(17))
    board.save(R / 'MOR-X_Stop_Comparison.png')


if __name__ == '__main__':
    overview()
    animation()
    stop_comparison()
