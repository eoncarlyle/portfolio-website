"""Renders the reduced-units Lennard-Jones potential as an SVG styled for the site's dark theme.

Usage: python diagramming/lennard_jones_plot.py [output.svg]
Requires: matplotlib, numpy
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

ROOT = Path(__file__).parent.parent
FONT_DIR = ROOT / "portfolio-application/WebRoot/font"
OUTPUT = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "portfolio-application/WebRoot/images/lennard-jones-potential.svg")

# Catppuccin Mocha values from the site's index css
BACKGROUND, FOREGROUND, MUTED, CURVE = "#1e1e2e", "#bac2de", "#585b70", "#f2cdcd"

for font_file in FONT_DIR.glob("FamiljenGrotesk-*.ttf"):
    font_manager.fontManager.addfont(font_file)

plt.rcParams.update({
    "font.family": "Familjen Grotesk",
    "font.size": 16,
    "mathtext.fontset": "custom",
    "mathtext.rm": "Familjen Grotesk",
    "mathtext.it": "Familjen Grotesk:italic",
    "mathtext.cal": "Familjen Grotesk",
    "mathtext.fallback": "cm",  # Greek glyphs, if the site font lacks them
    # Text becomes outlines, so the SVG needs no webfont when loaded through <img>
    "svg.fonttype": "path",
    "svg.hashsalt": "lennard-jones",
})


LINE_WIDTH = 2.5
DASHES = (0, (6, 4))


def lj(r):
    return 4 * (r**-12 - r**-6)


r_min = 2 ** (1 / 6)
r = np.linspace(0.9, 4, 2000)

fig, ax = plt.subplots(figsize=(9, 5.6), facecolor=BACKGROUND)
ax.set_facecolor(BACKGROUND)

ax.plot(r, lj(r), color=CURVE, linewidth=LINE_WIDTH)
ax.axhline(0, color=MUTED, linewidth=LINE_WIDTH, linestyle=DASHES, zorder=0)
ax.plot([r_min, r_min], [-1.5, -1], color=MUTED, linewidth=LINE_WIDTH, linestyle=":")
ax.plot([0, r_min], [-1, -1], color=MUTED, linewidth=LINE_WIDTH, linestyle=":")
ax.plot(r_min, -1, "o", color=CURVE, markersize=7)
ax.annotate(r"$r_\mathrm{m}$", (r_min, -1.5), xytext=(8, 6), textcoords="offset points",
            ha="left", va="bottom", color=FOREGROUND, fontsize=18)

ax.set(xlim=(0, 4), ylim=(-1.5, 3.5), xticks=range(5), yticks=range(-1, 4))
ax.set_xlabel(r"$r\,/\,\sigma$", color=FOREGROUND, fontsize=20)
ax.set_ylabel(r"$V_\mathrm{LJ}\,/\,\varepsilon$", color=FOREGROUND, fontsize=20)

ax.tick_params(colors=FOREGROUND, direction="in", top=True, right=True, length=6, width=1.2, pad=8)
for spine in ax.spines.values():
    spine.set_color(FOREGROUND)
    spine.set_linewidth(1.2)

fig.tight_layout()
fig.savefig(OUTPUT, facecolor=BACKGROUND, metadata={"Date": None})
print(f"Wrote {OUTPUT}")
