#!/usr/bin/env python3
"""Draws the icons and the welcome banner (macOS only; the results are committed).

    scripts/icons.py <upstream checkout>     # it has the SVG renderer

Everything comes from one outline, DRAGON, in the units of the wallpaper it
was traced from.
"""
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "icons"
RENDER = Path(sys.argv[1]) / "packaging/icons/render.swift"
BLUE, BLACK = "#347AFF", "#000000"  # nothing else is drawn

DRAGON = [
    # Top wing, shoulder, neck, spikes, head, throat, body and both tails.
    "M485,349 C640,330 800,340 934,396 C930,440 945,489 985,489 C1025,489 1058,497 1088,510 L1085,490 "
    "C1092,506 1100,517 1114,523 L1112,503 C1120,520 1128,531 1140,537 L1138,517 C1146,535 1155,546 1166,550 "
    "L1181,548 L1203,583 L1200,587 C1212,598 1225,606 1244,606 L1218,626 C1205,612 1195,601 1180,594 "
    "C1165,588 1150,582 1152,562 C1090,533 1050,515 1000,514 C945,514 912,550 912,600 C912,655 955,699 1025,699 "
    "C1180,699 1302,745 1300,872 C1290,790 1210,735 1132,722 C1230,755 1270,850 1265,967 "
    "C1258,860 1205,770 1150,745 C1100,722 1050,722 1000,720 C930,717 886,665 886,606 C886,555 905,525 950,498 "
    "L917,406 C800,365 640,345 485,349 Z",
    "M457,462 C600,395 760,395 913,412 L917,429 C760,405 620,415 457,462 Z",
    "M544,566 C640,490 780,440 920,438 L927,456 C780,458 660,505 544,566 Z",
    "M1003,442 C1080,462 1140,500 1179,543 L1168,543 C1130,500 1080,465 1003,442 Z",
]
LEFT, TOP, WIDE, HIGH = 457, 338, 845, 629


def dragon(size, width, line, color=BLUE):
    """The outline alone, `line` icon pixels thick; 0 is a plain shape."""
    scale = width / WIDE
    place = (f"translate({size / 2:.2f} {size / 2:.2f}) scale({scale:.5f}) "
             f"translate({-(LEFT + WIDE / 2)} {-(TOP + HIGH / 2)})")
    paths = "".join(f'<path d="{d}"/>' for d in DRAGON)
    thick = (line or size * .012) / scale
    return (f'<g transform="{place}" fill="{"none" if line else color}" stroke="{color}" '
            f'stroke-width="{thick:.2f}" stroke-linejoin="round">{paths}</g>')


def svg(size, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
            f'{body}</svg>\n')


def rust(rows=51):
    """DRAGON as the app paints it: smooth curves, a line being a straight one."""
    shapes = []
    for d in DRAGON:
        at, start, curves = None, None, []
        for command, numbers in re.findall(r"([MCLZ])([^MCLZ]*)", d):
            values = [float(n) for n in re.findall(r"-?[\d.]+", numbers)]
            if command == "M":
                start = at = values
            elif command == "L":
                curves.append([*at, *values, *values])
                at = values
            elif command == "C":
                curves.append(values)
                at = values[-2:]
        lines = "".join(f"            [{', '.join(f'{v:.1f}' for v in c)}],\n" for c in curves)
        shapes.append(f"    (\n        [{start[0]:.1f}, {start[1]:.1f}],\n        &[\n{lines}        ],\n    ),\n")
    unit = HIGH / (rows * 4 - 2)
    lengths = ", ".join(f"{sum(math.dist(a, b) for a, b in zip(shape, shape[1:] + shape[:1])):.1f}" for shape in polygons())
    return f'''/// The dragon's outline: where each shape starts, and its curves (two control
/// points and the end). Written by wahh-shell's scripts/icons.py.
#[allow(clippy::type_complexity)]
const DRAGON: &[([f32; 2], &[[f32; 6]])] = &[
{"".join(shapes)}];
/// How long each shape's outline is.
const DRAGON_LENGTHS: [f32; {len(DRAGON)}] = [{lengths}];
/// The corner and the height of the box around it, as `ROSE` leaves it.
const DRAGON_BOX: (f32, f32, f32) = ({LEFT - unit / 2:.3f}, {TOP - unit / 2:.3f}, {rows * 4 * unit:.3f});

/// The dragon in one smooth line, `height` px tall, its box's corner at `left`, `top`.
pub fn paint_dragon(window: &mut Window, left: f32, top: f32, height: f32, color: Hsla) {{
    paint_dragon_drawn(window, left, top, height, color, 1.0);
}}

/// [`paint_dragon`] with only the first `drawn` (0..1) of each shape's outline.
pub fn paint_dragon_drawn(
    window: &mut Window,
    left: f32,
    top: f32,
    height: f32,
    color: Hsla,
    drawn: f32,
) {{
    if drawn <= 0.0 {{
        return;
    }}
    let (x0, y0, high) = DRAGON_BOX;
    let k = height / high;
    let at = |x: f32, y: f32| point(px(left + (x - x0) * k), px(top + (y - y0) * k));
    let width = px((6.5 * k).max(1.0));
    for ((start, curves), length) in DRAGON.iter().zip(DRAGON_LENGTHS) {{
        let mut line = PathBuilder::stroke(width);
        if drawn < 1.0 {{
            let length = length * k;
            line = line.dash_array(&[px(length * drawn), px(length * 2.0)]);
        }}
        line.move_to(at(start[0], start[1]));
        for c in *curves {{
            line.cubic_bezier_to(at(c[4], c[5]), at(c[0], c[1]), at(c[2], c[3]));
        }}
        line.close();
        if let Ok(line) = line.build() {{
            window.paint_path(line, color);
        }}
    }}
}}

'''


def polygons():
    """DRAGON's curves as short lines."""
    for d in DRAGON:
        points = []
        for command, numbers in re.findall(r"([MCLZ])([^MCLZ]*)", d):
            values = [float(n) for n in re.findall(r"-?[\d.]+", numbers)]
            pairs = list(zip(values[::2], values[1::2]))
            if command == "C":
                a, (b, c, e) = points[-1], pairs
                for i in range(1, 25):
                    t = i / 24
                    k = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)
                    points.append(tuple(sum(w * p[axis] for w, p in zip(k, (a, b, c, e))) for axis in (0, 1)))
            else:
                points += pairs
        yield points


def braille(rows=51, hollow=True):
    """The dragon as the banner's braille art, all in one shade: three
    times finer than the rose, so its dots join into a line."""
    high = rows * 4
    unit = HIGH / (high - 2)
    wide = int(WIDE / unit) + 3
    shapes = list(polygons())

    def lit(px, py):
        inside, near = False, 1e9
        for shape in shapes:
            within = False
            for (x1, y1), (x2, y2) in zip(shape, shape[1:] + shape[:1]):
                if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1:
                    within = not within
                dx, dy = x2 - x1, y2 - y1
                t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy or 1)))
                near = min(near, ((px - x1 - t * dx) ** 2 + (py - y1 - t * dy) ** 2) ** .5)
            inside = inside or within
        return near < unit * 1.1 if hollow else inside or near < unit * .55

    dots = {(x, y) for y in range(high) for x in range(wide)
            if lit(LEFT + (x - .5) * unit, TOP + (y - .5) * unit)}
    order = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]
    art, shades = [], []
    for row in range(rows):
        line = shade = ""
        for col in range((wide + 1) // 2):
            on = [i for i, (dx, dy) in enumerate(order) if (col * 2 + dx, row * 4 + dy) in dots]
            line += chr(0x2800 + sum(1 << i for i in on)) if on else " "
            shade += "6" if on else " "
        art.append(line.rstrip())
        shades.append(shade.rstrip())
    return art, shades


LETTERS = {
    "w": ["", "", "", "X...X", "X...X", "X.X.X", "X.X.X", ".X.X."],
    "a": ["", "", "", ".XXX.", "....X", ".XXXX", "X...X", ".XXXX"],
    "h": ["X....", "X....", "X....", "X.XX.", "XX..X", "X...X", "X...X", "X...X"],
    "-": ["", "", "", "", "", "XXX", "", ""],
    "s": ["", "", "", ".XXXX", "X....", ".XXX.", "....X", "XXXX."],
    "e": ["", "", "", ".XXX.", "X...X", "XXXXX", "X....", ".XXXX"],
    "l": ["X"] * 8,
}


def wordmark(text, lines=11):
    """`text` leaning in pixel letters over their shadow, in half blocks."""
    ink, left = set(), 2
    for ch in text:
        glyph = LETTERS[ch]
        for r, row in enumerate(glyph):
            for c, dot in enumerate(row):
                if dot != "X":
                    continue
                for dx in (0, 1):
                    for dy in (0, 1):
                        y = 2 + r * 2 + dy
                        ink.add((left + c * 2 + dx + (17 - y) // 2, y))
        left += max(map(len, glyph)) * 2 + 2
    shadow = {(x - 2, y + 2) for x, y in ink}
    out = []
    for row in range(lines):
        line = ""
        for x in range(max(x for x, _ in ink) + 1):
            top, bottom = (x, row * 2) in ink, (x, row * 2 + 1) in ink
            behind = (x, row * 2) in shadow or (x, row * 2 + 1) in shadow
            line += "█" if top and bottom else "▀" if top else "▄" if bottom else "▒" if behind else " "
        out.append(line.rstrip())
    return out


def mac_layers(work):
    """The icon as Icon Composer keeps it, compiled: macOS then draws the
    dragon in the person's own icon style (dark, clear or tinted) as it does
    other apps' instead of guessing from a flat picture."""
    icon = work / "AppIcon.icon"
    (icon / "Assets").mkdir(parents=True)
    # Without the squircle, which macOS cuts itself: the canvas is all body.
    (icon / "Assets/dragon.svg").write_text(svg(1024, dragon(1024, 800, 11)))

    def solid(color):
        return {"solid": "srgb:" + ",".join(f"{int(color[i:i + 2], 16) / 255:.5f}" for i in (1, 3, 5)) + ",1.00000"}
    (icon / "icon.json").write_text(json.dumps({
        "fill-specializations": [{"value": solid(BLACK)}, {"appearance": "tinted", "value": "system-dark"}],
        "groups": [{
            "layers": [{
                "name": "dragon",
                "image-name": "dragon.svg",
                "glass": False,
                # A tint takes its strength from the lightness: white is all of it.
                "fill-specializations": [{"value": solid(BLUE)}, {"appearance": "tinted", "value": solid("#FFFFFF")}],
            }],
            "shadow": {"kind": "none", "opacity": 0},
            "translucency": {"enabled": False, "value": 0},
        }],
        "supported-platforms": {"squares": ["macOS"]},
    }, indent=2))
    out = work / "compiled"
    out.mkdir()
    subprocess.run(["xcrun", "actool", str(icon), "--compile", str(out), "--app-icon", "AppIcon",
                    "--platform", "macosx", "--target-device", "mac", "--minimum-deployment-target", "11.0",
                    "--output-partial-info-plist", str(out / "partial.plist"),
                    "--errors", "--warnings", "--output-format", "human-readable-text"], check=True)
    return out / "Assets.car"


def main():
    desktop, phone = HERE / "desktop", HERE / "phone"
    desktop.mkdir(exist_ok=True)
    phone.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)

        def render(name, text, *pairs):
            (work / name).write_text(text)
            subprocess.run(["swift", str(RENDER), str(work / name), *(str(p) for pair in pairs for p in pair)], check=True)

        # macOS: an 824 px body in a 1024 canvas, as Apple's template. Small
        # sizes get a plain dragon: the outline would be a blur there.
        body = f'<rect x="100" y="100" width="824" height="824" rx="186" fill="{BLACK}"/>'
        for sizes, art in (((64, 128, 256, 512, 1024), dragon(1024, 680, 6)), ((16, 32), dragon(1024, 700, 0))):
            render(f"mac{sizes[0]}.svg", svg(1024, body + art), *((work / f"{s}.png", s) for s in sizes))
        iconset = work / "AppIcon.iconset"
        iconset.mkdir()
        for s in (16, 32, 128, 256, 512):
            shutil.copy(work / f"{s}.png", iconset / f"icon_{s}x{s}.png")
            shutil.copy(work / f"{s * 2}.png", iconset / f"icon_{s}x{s}@2x.png")
        subprocess.run(["iconutil", "--convert", "icns", "--output", str(desktop / "AppIcon.icns"), str(iconset)], check=True)
        shutil.copy(work / "512.png", desktop / "icon-512.png")
        shutil.copy(mac_layers(work), HERE / "Assets.car")
        # The phone cuts its own shape: full bleed, the dragon in the safe zone.
        full = svg(512, f'<rect width="512" height="512" fill="{BLACK}"/>' + dragon(512, 370, 3.6))
        (phone / "icon.svg").write_text(full)
        render("phone.svg", full, (phone / "icon-192.png", 192), (phone / "icon-512.png", 512))
        # Android draws the badge's shape in one color.
        render("badge.svg", svg(96, dragon(96, 90, 0, "#FFFFFF")), (phone / "badge.png", 96))
    rose, shade = braille()
    banner = {"ROSE": rose, "ROSE_SHADE": shade, "TEXT_LOGO": wordmark("wahh-shell")}
    (ROOT / "theme/banner.json").write_text(json.dumps(banner, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "theme/dragon.rs").write_text(rust(), encoding="utf-8")
    print("\n".join(banner["ROSE"] + banner["TEXT_LOGO"]))


main()
