#!/usr/bin/env python3
"""Draws the icons (macOS only; the results are committed).

    scripts/icons.py <upstream checkout>     # it has the SVG renderer

A pixel W in Blue Glitch's blue, with one row torn sideways.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "icons"
RENDER = Path(sys.argv[1]) / "packaging/icons/render.swift"
W = ["X.....X", "X.....X", "X..X..X", "X..X..X", "X.X.X.X", "XX...XX", "X.....X"]
TORN = 3
BLUE, CYAN, DARK, DEEP = "#347AFF", "#5CE1FF", "#0A1638", "#02040C"


def letter(size, width, color=BLUE, ghost=CYAN):
    cell = width / 7
    left = top = (size - width) / 2
    out = []
    for r, row in enumerate(W):
        for c, dot in enumerate(row):
            if dot != "X":
                continue
            x, y, side = left + c * cell, top + r * cell, cell * .9
            if r == TORN:
                if ghost:
                    out.append(f'<rect x="{x - cell * .3:.1f}" y="{y:.1f}" width="{side:.1f}" height="{side:.1f}" fill="{ghost}"/>')
                x += cell * .4
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{side:.1f}" height="{side:.1f}" fill="{color}"/>')
    return "".join(out)


def svg(size, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
            f'<defs><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{DARK}"/>'
            f'<stop offset="1" stop-color="{DEEP}"/></linearGradient></defs>{body}</svg>\n')


desktop, phone = HERE / "desktop", HERE / "phone"
desktop.mkdir(exist_ok=True)
phone.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as folder:
    work = Path(folder)

    def render(name, text, *pairs):
        (work / name).write_text(text)
        subprocess.run(["swift", str(RENDER), str(work / name), *(str(p) for pair in pairs for p in pair)], check=True)

    # macOS: an 824 px body in a 1024 canvas, as Apple's template.
    mac = svg(1024, '<rect x="100" y="100" width="824" height="824" rx="186" fill="url(#b)"/>' + letter(1024, 500))
    render("mac.svg", mac, *((work / f"{s}.png", s) for s in (16, 32, 64, 128, 256, 512, 1024)))
    iconset = work / "AppIcon.iconset"
    iconset.mkdir()
    for s in (16, 32, 128, 256, 512):
        shutil.copy(work / f"{s}.png", iconset / f"icon_{s}x{s}.png")
        shutil.copy(work / f"{s * 2}.png", iconset / f"icon_{s}x{s}@2x.png")
    subprocess.run(["iconutil", "--convert", "icns", "--output", str(desktop / "AppIcon.icns"), str(iconset)], check=True)
    shutil.copy(work / "512.png", desktop / "icon-512.png")
    # The phone cuts its own shape: full bleed, the letter inside the safe zone.
    full = svg(512, '<rect width="512" height="512" fill="url(#b)"/>' + letter(512, 270))
    (phone / "icon.svg").write_text(full)
    render("phone.svg", full, (phone / "icon-192.png", 192), (phone / "icon-512.png", 512))
    # Android draws the badge's shape in one color.
    render("badge.svg", svg(96, letter(96, 76, "#FFFFFF", None)), (phone / "badge.png", 96))
