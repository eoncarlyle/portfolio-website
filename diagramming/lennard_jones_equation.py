"""Typesets the Lennard-Jones potential as an SVG in Computer Modern, colored for the site's dark theme.

Usage: python diagramming/lennard_jones_equation.py [output.svg]
Requires: matplotlib
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).parent.parent
OUTPUT = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "portfolio-application/WebRoot/images/lennard-jones-equation.svg")

# Catppuccin Mocha values from the site's index css
BACKGROUND, FOREGROUND = "#1e1e2e", "#bac2de"

plt.rcParams.update({
    # Computer Modern, the default LaTeX font, which matplotlib bundles
    "mathtext.fontset": "cm",
    # Text becomes outlines, so the SVG needs no webfont when loaded through <img>
    "svg.fonttype": "path",
    "svg.hashsalt": "lennard-jones",
})

EQUATION = (
    r"$V_\mathrm{LJ}(r)\;=\;4\varepsilon"
    r"\left[\left(\dfrac{\sigma}{r}\right)^{12}-\left(\dfrac{\sigma}{r}\right)^{6}\right]$"
)

fig = plt.figure(figsize=(7, 1.6), facecolor=BACKGROUND)
fig.text(0.5, 0.5, EQUATION, color=FOREGROUND, fontsize=34, ha="center", va="center")
fig.savefig(OUTPUT, facecolor=BACKGROUND, bbox_inches="tight", pad_inches=0.25, metadata={"Date": None})
print(f"Wrote {OUTPUT}")
