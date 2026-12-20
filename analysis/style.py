"""One look for every figure: white surface, recessive grid and axes, thin marks, at most three categorical hues."""
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent / "figures"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"  # categorical slots 1-3, validated all-pairs
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
GREY = "#9a9a9a"
RUN_COLOR = {1: BLUE, 2: ORANGE}  # blue and orange mean column-run-1 and column-run-2, and nothing else
RUN_MARKER = {1: "o", 2: "s"}
RUN_NAME = {1: "Column-run-1", 2: "Column-run-2"}
ERR_LABEL = "(fit − Cary) / Cary (%)"

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.edgecolor": INK2, "axes.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "lines.linewidth": 2, "lines.markersize": 5, "legend.frameon": False, "legend.fontsize": 8,
    "savefig.dpi": 300, "savefig.bbox": "tight",
})


def panel(ax, letter):
    ax.set_title(letter, loc="left", fontweight="bold")


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{ext}")
    plt.close(fig)
    return OUT / f"{name}.png"
