import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK = "#1F2933"
MUTED = "#5B6770"
BLUE = "#2166AC"
RED = "#B2182B"
ORANGE = "#D6604D"
GREY = "#9AA5AD"
LIGHT = "#E8EDF2"
GREEN = "#1B7837"

FONT = "DejaVu Sans"


def apply_style():
    plt.rcParams.update({
        "font.family": FONT,
        "font.size": 10,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": INK,
        "axes.titlecolor": INK,
        "axes.linewidth": 0.8,
        "xtick.color": INK,
        "ytick.color": INK,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "grid.color": LIGHT,
        "grid.linewidth": 0.8,
        "savefig.facecolor": "white",
    })


def add_source_note(fig, note):
    fig.subplots_adjust(bottom=0.16, top=0.88, left=0.08, right=0.96)
    fig.text(0.02, 0.018, note, ha="left", va="bottom", fontsize=8, color=MUTED, wrap=True)


def save_figure(fig, path):
    fig.savefig(path, dpi=220)
    plt.close(fig)


def signed(value, digits=2):
    return f"{value:+.{digits}f}"
