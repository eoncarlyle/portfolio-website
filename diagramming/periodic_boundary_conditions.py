"""Draws the minimum-image convention for periodic boundary conditions as an SVG in the site's dark theme.

Adapted from Limiteperiodicite.svg (a LibreOffice Draw diagram). A central cell holds three particles,
surrounded by eight faded periodic images. The red path shows the interaction between particle i and
the nearest image of particle j, which sits across the cell boundary.

Usage: python diagramming/periodic_boundary_conditions.py [output.svg]
Requires: nothing beyond the standard library
"""
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
OUTPUT = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "portfolio-application/WebRoot/images/periodic-boundary-conditions.svg")

# Catppuccin Mocha values from the site's index css and code theme
BACKGROUND, GRID, TEXT = "#1e1e2e", "#585b70", "#cdd6f4"
PARTICLE_I, PARTICLE_J, PARTICLE_K, INTERACTION = "#a6e3a1", "#94e2d5", "#cba6f7", "#f38ba8"

CELL = 3000
ORIGIN = 3500  # top-left corner of the central cell
RADIUS = 250
IMAGE_OPACITY = 0.45
OFFSETS = [(dx * CELL, dy * CELL) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]

PARTICLES = [("i", PARTICLE_I, 4050, 4050), ("j", PARTICLE_J, 4050, 5950), ("k", PARTICLE_K, 5750, 5450)]

# Particle i carries a velocity arrow, whose tip crosses the cell boundary toward the image of j
ARROW_LENGTH, ARROW_HEAD_LENGTH, ARROW_HEAD_WIDTH = 1050, 413, 275


def circle(color, x, y, opacity):
    return f'<circle cx="{x}" cy="{y}" r="{RADIUS}" fill="{color}" fill-opacity="{opacity}"/>'


def arrow(x, y):
    tip = y - ARROW_LENGTH
    base = tip + ARROW_HEAD_LENGTH
    half = ARROW_HEAD_WIDTH / 2
    return (
        f'<line x1="{x}" y1="{y}" x2="{x}" y2="{base}" stroke="{TEXT}" stroke-width="50"/>'
        f'<polygon points="{x},{tip} {x - half},{base} {x + half},{base}" fill="{TEXT}"/>'
    )


def grid_lines():
    edges = [ORIGIN + CELL * n for n in (-1, 0, 1, 2)]
    span = (edges[0], edges[-1])
    lines = [f'<line x1="{e}" y1="{span[0]}" x2="{e}" y2="{span[1]}"/>' for e in edges]
    lines += [f'<line x1="{span[0]}" y1="{e}" x2="{span[1]}" y2="{e}"/>' for e in edges]
    return f'<g stroke="{GRID}" stroke-width="12" stroke-dasharray="53 53">{"".join(lines)}</g>'


def images_and_particles():
    shapes = []
    for dx, dy in OFFSETS:
        is_central = (dx, dy) == (0, 0)
        for name, color, x, y in PARTICLES:
            # Only particle j is drawn faded inside the central cell: it is the one i interacts with
            opacity = 1 if is_central and name != "j" else IMAGE_OPACITY
            shapes.append(circle(color, x + dx, y + dy, opacity))
            if name == "i":
                shapes.append(arrow(x + dx, y + dy))
    return "".join(shapes)


def interaction():
    ix, iy = 4050, 4050
    jx_image, jy_image = 4050, 5950 - CELL
    jx, jy = 4050, 5950
    detour_x = 4800
    start_x = jx_image + RADIUS + 50
    head_length, head_half = 218, 72
    return (
        # Highlights the interacting pair: i and the image of j just above the cell
        f'<ellipse cx="{ix}" cy="{(iy + jy_image) / 2:g}" rx="450" ry="{(iy - jy_image) / 2 + 450:g}" '
        f'fill="{INTERACTION}" fill-opacity="0.12" stroke="{INTERACTION}" stroke-width="25"/>'
        # The image of j maps back to j inside the cell
        f'<polyline points="{start_x},{jy_image} {detour_x},{jy_image} {detour_x},{jy} {jx + RADIUS + head_length},{jy}" '
        f'fill="none" stroke="{INTERACTION}" stroke-width="45" stroke-dasharray="45 60"/>'
        f'<polygon points="{jx + RADIUS},{jy} {jx + RADIUS + head_length},{jy - head_half} '
        f'{jx + RADIUS + head_length},{jy + head_half}" fill="{INTERACTION}"/>'
    )


# Crop to the 3x3 grid, leaving room above for the arrow tips
X, Y, W, H = 300, -100, 9400, 9800

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X} {Y} {W} {H}" role="img" aria-labelledby="title">
<title id="title">Periodic boundary conditions: a central cell with three particles surrounded by eight faded periodic images</title>
<rect x="{X}" y="{Y}" width="{W}" height="{H}" fill="{BACKGROUND}"/>
{grid_lines()}
<rect x="{ORIGIN}" y="{ORIGIN}" width="{CELL}" height="{CELL}" fill="none" stroke="{TEXT}" stroke-width="40"/>
{images_and_particles()}
{interaction()}
</svg>
"""

OUTPUT.write_text(svg)
print(f"Wrote {OUTPUT}")
